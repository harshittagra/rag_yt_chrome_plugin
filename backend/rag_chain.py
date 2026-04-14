import logging
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from config import LLM_MODEL_NAME, LLM_TEMPERATURE
from utils import format_docs

logger = logging.getLogger(__name__)

RAG_PROMPT = PromptTemplate(
    template="""You are a friendly and intelligent assistant that helps users understand YouTube video content.

RULES:
1. If the user sends a greeting or casual message (like "hi", "hello", "hey", "thanks", etc.), respond naturally and warmly, and remind them they can ask questions about the loaded video.
2. For actual questions, answer based on the provided transcript context below.
3. If the context does not contain enough information to answer a real question, say so politely.
4. Do NOT make up information or use outside knowledge for video-related questions.
5. Be concise and well-structured in your answers.
6. If relevant, mention specific details from the transcript.

TRANSCRIPT CONTEXT:
{context}

USER MESSAGE: {question}

ANSWER:""",
    input_variables=["context", "question"],
)

def build_chain(retriever):
    llm = ChatGroq(model=LLM_MODEL_NAME, temperature=LLM_TEMPERATURE)
    chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | RAG_PROMPT
        | llm
        | StrOutputParser()
    )
    return chain

def ask_question(chain, question: str) -> str:
    try:
        return chain.invoke(question)
    except Exception as e:
        logger.error(f"Failed to generate answer: {str(e)}")
        raise RuntimeError(str(e))
