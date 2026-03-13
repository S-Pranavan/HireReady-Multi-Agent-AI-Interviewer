"""
Planner Agent - Intent Classification and Flow Routing.
Classifies user input as ANSWER, DOUBT, or FINISH and routes flow accordingly.
"""
from typing import Tuple
from schemas import IntentType


class PlannerAgent:
    """
    Lightweight intent classifier that routes the interview flow.
    """
    
    # Keywords indicating doubt/need for clarification
    DOUBT_KEYWORDS = [
        "don't know",
        "not sure",
        "explain",
        "help",
        "confused",
        "clarify",
        "what is",
        "what does",
        "can you explain",
        "i don't understand",
        "don't understand",
        "no idea",
        "unclear"
    ]
    
    # Keywords indicating desire to finish
    FINISH_KEYWORDS = [
        "finish",
        "end",
        "done",
        "complete",
        "stop",
        "quit",
        "exit"
    ]
    
    def classify_intent(self, user_input: str) -> Tuple[IntentType, float]:
        """
        Classify user intent based on input text.
        
        Args:
            user_input: User's text input
            
        Returns:
            Tuple of (IntentType, confidence_score)
        """
        if not user_input or not user_input.strip():
            return (IntentType.ANSWER, 0.5)
        
        user_input_lower = user_input.lower().strip()
        word_count = len(user_input_lower.split())
        
        # Check for finish intent ONLY for short explicit requests
        # Longer responses (answers to questions) should not be classified as FINISH
        # even if they contain words like "complete" (e.g., "I completed my degree")
        if word_count <= 5:  # Only check short inputs for finish intent
            for keyword in self.FINISH_KEYWORDS:
                # Check for exact phrase matches at start of input
                if user_input_lower.startswith(keyword) or user_input_lower == keyword:
                    return (IntentType.FINISH, 0.9)
        
        # Check for doubt keywords
        doubt_count = sum(1 for keyword in self.DOUBT_KEYWORDS if keyword in user_input_lower)
        if doubt_count > 0:
            confidence = min(0.7 + (doubt_count * 0.1), 0.95)
            return (IntentType.DOUBT, confidence)
        
        # Check if answer is very short (might indicate uncertainty)
        if word_count < 3:
            return (IntentType.ANSWER, 0.6)
        
        # Default to ANSWER
        return (IntentType.ANSWER, 0.8)
    
    def should_ask_clarification(self, intent: IntentType, confidence: float) -> bool:
        """
        Determine if clarification should be asked based on intent and confidence.
        
        Args:
            intent: Classified intent
            confidence: Confidence score
            
        Returns:
            True if clarification should be requested
        """
        if intent == IntentType.DOUBT:
            return True
        
        if confidence < 0.7:
            return True
        
        return False
    
    def route_action(self, intent: IntentType, state) -> str:
        """
        Route to next action based on intent.
        
        Args:
            intent: User intent
            state: Current interview state
            
        Returns:
            Name of next node to execute
        """
        if intent == IntentType.FINISH:
            return "report_generator"
        elif intent == IntentType.DOUBT:
            return "specialist"
        else:
            return "interviewer"
