"""
Google Generative AI (Gemini) service integration.

This module provides integration with Google's Generative AI API (Gemini)
for generating intelligent chat responses based on user queries and product context.

Features:
- Connect to Google Gemini API
- Generate contextual responses about shoe products
- Format prompts with product information
- Handle API errors gracefully

Author: E-Commerce Chat AI Project
"""

import os
from typing import Optional, List
import google.generativeai as genai
from src.domain.exceptions import ChatServiceError


class GeminiService:
    """
    Service for generating AI responses using Google Gemini API.
    
    Handles communication with the Google Generative AI API to provide
    intelligent responses about shoe products based on user queries.
    
    Attributes:
        api_key (str): Google Generative AI API key
        model_name (str): Name of the Gemini model to use
    """
    
    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-pro"):
        """
        Initialize the Gemini service.
        
        Args:
            api_key (Optional[str]): Google Generative AI API key.
                                     If None, will try to read from GEMINI_API_KEY env var.
            model_name (str): Name of the Gemini model (default: "gemini-pro")
            
        Raises:
            ChatServiceError: If API key is not provided or invalid
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model_name = model_name
        
        if not self.api_key:
            raise ChatServiceError(
                "GEMINI_API_KEY not found. Please set it in .env file or pass it to GeminiService."
            )
        
        # Configure the Generative AI library
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.model_name)
        except Exception as e:
            raise ChatServiceError(f"Failed to initialize Gemini API: {str(e)}")
    
    def generate_response(
        self,
        user_message: str,
        products: List[dict],
        conversation_context: str = ""
    ) -> str:
        """
        Generate an AI response based on user message and product information.
        
        Constructs a prompt with user query, product context, and conversation history,
        then sends it to Gemini API for generating a contextual response.
        
        Args:
            user_message (str): The user's question or request
            products (List[dict]): Available products to consider in response
            conversation_context (str): Previous conversation history for context
            
        Returns:
            str: AI-generated response about the products
            
        Raises:
            ChatServiceError: If API call fails or response cannot be generated
            
        Example:
            >>> service = GeminiService()
            >>> response = service.generate_response(
            ...     user_message="I want running shoes under $150",
            ...     products=[{"name": "Nike Air", "price": 129.99, ...}],
            ...     conversation_context="Previous: User asked about Nike products"
            ... )
        """
        try:
            # Construct the prompt for Gemini
            prompt = self._build_prompt(
                user_message=user_message,
                products=products,
                conversation_context=conversation_context
            )
            
            # Call Gemini API to generate response
            response = self.model.generate_content(prompt)
            
            # Extract and return the generated text
            if response.text:
                return response.text
            else:
                raise ChatServiceError("Gemini API returned empty response")
                
        except ChatServiceError:
            raise
        except Exception as e:
            raise ChatServiceError(f"Error generating response with Gemini: {str(e)}")
    
    def _build_prompt(
        self,
        user_message: str,
        products: List[dict],
        conversation_context: str = ""
    ) -> str:
        """
        Build a formatted prompt for Gemini API.
        
        Constructs a well-structured prompt that includes:
        - Conversation context (if available)
        - User's question/request
        - Available products information
        - Instructions for the AI
        
        Args:
            user_message (str): The user's query
            products (List[dict]): Available shoe products
            conversation_context (str): Previous conversation history
            
        Returns:
            str: Formatted prompt for Gemini
        """
        # Start with system instruction
        prompt = """You are a helpful shoe e-commerce assistant. Your role is to help customers find the perfect shoes based on their preferences and needs.

You have access to the following shoe inventory and previous conversation history.

"""
        
        # Add conversation context if available
        if conversation_context:
            prompt += f"CONVERSATION HISTORY:\n{conversation_context}\n\n"
        
        # Add available products
        if products:
            prompt += "AVAILABLE PRODUCTS:\n"
            for idx, product in enumerate(products, 1):
                prompt += f"\n{idx}. {product.get('name', 'Unknown')}\n"
                prompt += f"   Brand: {product.get('brand', 'N/A')}\n"
                prompt += f"   Category: {product.get('category', 'N/A')}\n"
                prompt += f"   Price: ${product.get('price', 0):.2f}\n"
                prompt += f"   Stock: {product.get('stock', 0)} units\n"
                if product.get('description'):
                    prompt += f"   Description: {product.get('description')}\n"
        else:
            prompt += "AVAILABLE PRODUCTS: No products currently available.\n\n"
        
        # Add user's current request
        prompt += f"\nCUSTOMER REQUEST:\n{user_message}\n\n"
        
        # Add instructions for response
        prompt += """INSTRUCTIONS:
1. Analyze the customer's request
2. Consider the available products
3. Provide helpful recommendations based on their needs
4. Be friendly and professional
5. If relevant products exist, highlight the best matches
6. If no suitable products are available, explain why and suggest alternatives
7. Keep your response concise but informative (2-3 paragraphs max)
"""
        
        return prompt
    
    def test_connection(self) -> bool:
        """
        Test the connection to Gemini API.
        
        Attempts a simple API call to verify the connection works.
        
        Returns:
            bool: True if connection is successful, False otherwise
        """
        try:
            test_prompt = "Say 'Hello' briefly."
            response = self.model.generate_content(test_prompt)
            return bool(response.text)
        except Exception:
            return False
