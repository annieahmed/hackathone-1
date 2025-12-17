import openai
import logging
from typing import List, Dict, Any
from config import OPENAI_API_KEY, MAX_CONTEXT_LENGTH
import tiktoken

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self):
        if OPENAI_API_KEY:
            openai.api_key = OPENAI_API_KEY
        else:
            logger.warning("OPENAI_API_KEY not set. Using mock responses for testing.")
        
        # Initialize tokenizer for context management
        self.tokenizer = tiktoken.encoding_for_model("gpt-3.5-turbo")
    
    def count_tokens(self, text: str) -> int:
        """Count the number of tokens in a text."""
        return len(self.tokenizer.encode(text))
    
    def truncate_context(self, context: str, max_tokens: int = MAX_CONTEXT_LENGTH) -> str:
        """Truncate context to fit within token limit."""
        tokens = self.tokenizer.encode(context)
        if len(tokens) <= max_tokens:
            return context
        
        # Truncate to max_tokens
        truncated_tokens = tokens[:max_tokens]
        truncated_text = self.tokenizer.decode(truncated_tokens)
        
        logger.warning(f"Context truncated from {len(tokens)} to {len(truncated_tokens)} tokens")
        return truncated_text
    
    def generate_response(self, query: str, context_list: List[Dict[str, Any]], max_tokens: int = 500) -> str:
        """Generate a response based on the query and provided context."""
        if not OPENAI_API_KEY:
            # Return mock response if API key is not set
            return f"This is a mock response to: '{query}'. In a real implementation, this would come from an LLM."
        
        # Build context string from retrieved documents
        context_parts = []
        for doc in context_list:
            content = doc.get("content", "")[:1000]  # Limit content length per document
            source = doc.get("source", "unknown")
            context_parts.append(f"Source: {source}\nContent: {content}\n---")
        
        full_context = "\n".join(context_parts)
        
        # Check context length and truncate if necessary
        full_context = self.truncate_context(full_context)
        
        # Create the prompt
        prompt = f"""
        Based on the following book content, please answer the question. 
        If the answer is not available in the provided context, please say so.

        CONTEXT:
        {full_context}

        QUESTION:
        {query}

        ANSWER:
        """
        
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system", 
                        "content": "You are an AI assistant helping readers understand content from an AI-driven book. Provide accurate, helpful answers based only on the provided context. If the information isn't available in the context, say so."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=max_tokens,
                temperature=0.3  # Lower temperature for more factual responses
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            raise