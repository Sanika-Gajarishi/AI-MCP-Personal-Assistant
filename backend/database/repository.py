from sqlalchemy import select, desc
from sqlalchemy.orm import Session

from backend.database.models import Conversation, Message


class ChatRepository:

    def __init__(self, db: Session):
        self.db = db

    def create_conversation(self, session_id: str, title: str = "New Chat"):
        conversation = Conversation(id=session_id, title=title)

        self.db.add(conversation)
        self.db.commit()
        self.db.refresh(conversation)

        return conversation

    def get_conversation(self, session_id: str):
        statement = select(Conversation).where(
            Conversation.id == session_id
        )

        return self.db.scalar(statement)

    def save_message(
        self,
        session_id: str,
        role: str,
        content: str
    ):
        message = Message(
            conversation_id=session_id,
            role=role,
            content=content
        )

        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)

        return message

    def get_messages(self, session_id: str):
        statement = (
            select(Message)
            .where(Message.conversation_id == session_id)
            .order_by(Message.created_at, Message.id)
        )

        return list(self.db.scalars(statement).all())

    
    def get_all_conversations(self):
        statement = (
             select(Conversation)
             .order_by(desc(Conversation.created_at))
        )

        return list(self.db.scalars(statement).all())  