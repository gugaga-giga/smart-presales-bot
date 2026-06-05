"""聊天服务模块，处理会话创建、消息发送、历史查询"""

import json
import time
from typing import AsyncGenerator, Optional

from loguru import logger
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import NotFoundException
from app.models.chat import ChatMessage, ChatSession, QALog
from app.schemas.chat import ChatRequest, ChatSessionCreate
from app.utils.pagination import paginate


class ChatService:
    """聊天服务类"""

    @staticmethod
    def create_session(
        db: Session, user_id: Optional[int], session_data: ChatSessionCreate
    ) -> ChatSession:
        """创建聊天会话"""
        session = ChatSession(
            user_id=user_id,
            title=session_data.title or "新对话",
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        return session

    @staticmethod
    def get_session_by_id(db: Session, session_id: int) -> ChatSession:
        """根据ID获取会话"""
        session = db.query(ChatSession).filter(
            ChatSession.id == session_id, ChatSession.is_deleted == 0
        ).first()
        if not session:
            raise NotFoundException(message="会话不存在")
        return session

    @staticmethod
    def get_session_list(
        db: Session,
        user_id: Optional[int] = None,
        page: int = 1,
        page_size: int = 10,
    ) -> dict:
        """获取会话列表"""
        query = db.query(ChatSession).filter(ChatSession.is_deleted == 0)

        if user_id:
            query = query.filter(ChatSession.user_id == user_id)

        query = query.order_by(ChatSession.updated_at.desc())
        return paginate(query, page, page_size)

    @staticmethod
    def delete_session(db: Session, session_id: int) -> None:
        """删除会话（软删除）"""
        session = ChatService.get_session_by_id(db, session_id)
        session.is_deleted = 1
        db.commit()

    @staticmethod
    def get_message_history(
        db: Session, session_id: int, page: int = 1, page_size: int = 50
    ) -> dict:
        """获取会话消息历史"""
        query = db.query(ChatMessage).filter(
            ChatMessage.session_id == session_id, ChatMessage.is_deleted == 0
        )
        query = query.order_by(ChatMessage.created_at.asc())
        return paginate(query, page, page_size)

    @staticmethod
    def save_message(
        db: Session,
        session_id: int,
        role: str,
        content: str,
        token_count: int = 0,
        sources: Optional[dict] = None,
        intent_type: Optional[str] = None,
    ) -> ChatMessage:
        """保存聊天消息"""
        message = ChatMessage(
            session_id=session_id,
            role=role,
            content=content,
            token_count=token_count,
            sources=sources,
            intent_type=intent_type,
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        return message

    @staticmethod
    def save_qa_log(
        db: Session,
        user_id: int,
        session_id: int,
        question: str,
        answer: str,
        intent_type: Optional[str] = None,
        sources: Optional[dict] = None,
        retrieval_time: int = 0,
        llm_time: int = 0,
        total_time: int = 0,
    ) -> QALog:
        """保存问答日志"""
        qa_log = QALog(
            user_id=user_id,
            session_id=session_id,
            question=question,
            answer=answer,
            intent_type=intent_type,
            sources=sources,
            retrieval_time=retrieval_time,
            llm_time=llm_time,
            total_time=total_time,
        )
        db.add(qa_log)
        db.commit()
        db.refresh(qa_log)
        return qa_log

    @staticmethod
    async def chat_stream(
        db: Session, chat_request: ChatRequest, user_id: Optional[int] = None
    ) -> AsyncGenerator[str, None]:
        """流式聊天接口"""
        start_time = time.time()

        # 获取或创建会话
        if chat_request.session_id:
            session = ChatService.get_session_by_id(db, chat_request.session_id)
        else:
            session = ChatService.create_session(
                db, user_id, ChatSessionCreate(title="新对话")
            )

        # 保存用户消息
        ChatService.save_message(db, session.id, "user", chat_request.message)

        # 构建上下文消息
        history = (
            db.query(ChatMessage)
            .filter(ChatMessage.session_id == session.id, ChatMessage.is_deleted == 0)
            .order_by(ChatMessage.created_at.asc())
            .all()
        )

        messages = []
        for msg in history:
            messages.append({"role": msg.role, "content": msg.content})

        # 调用LLM进行流式生成
        full_response = ""
        try:
            import openai

            client = openai.AsyncOpenAI(
                api_key=settings.LLM_API_KEY,
                base_url=settings.LLM_BASE_URL,
            )

            stream = await client.chat.completions.create(
                model=settings.LLM_MODEL_NAME,
                messages=messages,
                stream=True,
            )

            # 发送会话ID
            yield f"data: {json.dumps({'type': 'session', 'session_id': session.id}, ensure_ascii=False)}\n\n"

            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    yield f"data: {json.dumps({'type': 'content', 'content': content}, ensure_ascii=False)}\n\n"

        except Exception as e:
            logger.error(f"LLM调用失败: {e}")
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)}, ensure_ascii=False)}\n\n"
            return

        # 保存助手消息
        ChatService.save_message(db, session.id, "assistant", full_response)

        # 计算响应时间
        total_time = int((time.time() - start_time) * 1000)

        # 保存问答日志
        ChatService.save_qa_log(
            db,
            user_id=user_id or 0,
            session_id=session.id,
            question=chat_request.message,
            answer=full_response,
            total_time=total_time,
        )

        # 发送完成信号
        yield f"data: {json.dumps({'type': 'done', 'session_id': session.id}, ensure_ascii=False)}\n\n"
