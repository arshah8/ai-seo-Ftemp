#!/usr/bin/env python
"""
Email Analysis Skill
Reads emails, analyzes intent, calculates clarity score, and decides action
"""

import re
from typing import Dict, List, Tuple

class EmailAnalyzer:
    """Analyze emails for intent, clarity, and action needed"""
    
    # Intent keywords
    INTENT_KEYWORDS = {
        'content_creation': [
            'write', 'create', 'article', 'blog', 'post', 'content',
            'guide', 'tutorial', 'about'
        ],
        'optimization': [
            'optimize', 'improve', 'seo', 'ranking', 'update', 'refresh'
        ],
        'question': [
            'question', 'help', 'how', 'what', 'when', 'where', 'why'
        ],
        'reply': [
            're:', 'reply', 'response', 'thanks', 'great'
        ]
    }
    
    # Clarity indicators
    CLARITY_INDICATORS = {
        'topic': [
            'about', 'topic', 'subject', 'regarding', 'concerning'
        ],
        'requirements': [
            'include', 'must have', 'should have', 'need', 'require',
            'words', 'word count', 'length'
        ],
        'audience': [
            'for', 'audience', 'target', 'readers', 'users', 'beginners',
            'professionals', 'students'
        ],
        'examples': [
            'like', 'such as', 'for example', 'including', 'specifically'
        ]
    }
    
    def __init__(self):
        pass
    
    def analyze(self, email: Dict) -> Dict:
        """
        Analyze email and return analysis result

        Args:
            email: Dict with subject, snippet, from, etc.

        Returns:
            Dict with intent, clarity, questions, action
        """
        subject = email.get('subject', '')
        snippet = email.get('snippet', '')
        text = f"{subject} {snippet}".lower()

        # Detect intent
        intent = self.detect_intent(text)

        # Calculate clarity score
        clarity_score = self.calculate_clarity(text)

        # Check if duplicate
        is_duplicate = False  # TODO: Implement duplicate check

        # Identify missing info
        missing_info = self.identify_missing_info(text)

        # Generate questions
        questions = self.generate_questions(missing_info)

        # Decide action
        action = self.decide_action(intent, clarity_score, is_duplicate, questions)

        # Estimate cost
        cost_estimate = self.estimate_cost(intent, clarity_score)

        return {
            'intent': intent,
            'clarity_score': clarity_score,
            'is_duplicate': is_duplicate,
            'missing_info': missing_info,
            'questions': questions,
            'action': action,
            'cost_estimate': cost_estimate
        }
    
    def detect_intent(self, text: str) -> str:
        """Detect email intent"""
        scores = {}
        
        for intent, keywords in self.INTENT_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in text)
            scores[intent] = score
        
        # Return highest scoring intent
        if max(scores.values()) == 0:
            return 'unknown'
        
        return max(scores, key=scores.get)
    
    def calculate_clarity(self, text: str) -> int:
        """
        Calculate clarity score (0-100)
        
        Factors:
        - Has clear topic: +30
        - Has requirements: +30
        - Has audience: +20
        - Has examples: +20
        """
        score = 0
        
        # Check for topic
        for indicator in self.CLARITY_INDICATORS['topic']:
            if indicator in text:
                score += 30
                break
        
        # Check for requirements
        for indicator in self.CLARITY_INDICATORS['requirements']:
            if indicator in text:
                score += 30
                break
        
        # Check for audience
        for indicator in self.CLARITY_INDICATORS['audience']:
            if indicator in text:
                score += 20
                break
        
        # Check for examples
        for indicator in self.CLARITY_INDICATORS['examples']:
            if indicator in text:
                score += 20
                break
        
        return min(score, 100)
    
    def identify_missing_info(self, text: str) -> List[str]:
        """Identify missing information"""
        missing = []
        
        # Check if topic is specific
        if not any(indicator in text for indicator in self.CLARITY_INDICATORS['topic']):
            missing.append('topic')
        
        # Check if requirements specified
        if not any(indicator in text for indicator in self.CLARITY_INDICATORS['requirements']):
            missing.append('requirements')
        
        # Check if audience specified
        if not any(indicator in text for indicator in self.CLARITY_INDICATORS['audience']):
            missing.append('audience')
        
        return missing
    
    def generate_questions(self, missing_info: List[str]) -> List[str]:
        """Generate clarifying questions"""
        questions = []
        
        if 'topic' in missing_info:
            questions.append('What specific topic would you like me to write about?')
        
        if 'requirements' in missing_info:
            questions.append('What are your requirements? (word count, specific points to cover, etc.)')
        
        if 'audience' in missing_info:
            questions.append('Who is the target audience? (beginners, professionals, students, etc.)')
        
        return questions
    
    def decide_action(self, intent: str, clarity_score: int,
                     is_duplicate: bool, questions: List[str]) -> str:
        """
        Decide what action to take

        Returns:
            - 'PROCESS': Process immediately (NO CONFIRMATION)
            - 'ASK_QUESTIONS': Unclear, need clarification
            - 'DUPLICATE': Already processing similar request
            - 'IGNORE': Spam or not actionable
        """
        if is_duplicate:
            return 'DUPLICATE'

        if intent == 'unknown':
            return 'IGNORE'

        if intent == 'reply':
            return 'HANDLE_REPLY'

        # ALWAYS PROCESS - NO CONFIRMATION NEEDED
        return 'PROCESS'
    
    def estimate_cost(self, intent: str, clarity_score: int) -> Dict:
        """Estimate processing cost"""
        # Base estimates
        estimates = {
            'content_creation': {
                'words': 2500,
                'tokens': 3000,
                'cost_usd': 0.50,
                'time_min': 3
            },
            'optimization': {
                'words': 500,
                'tokens': 1000,
                'cost_usd': 0.20,
                'time_min': 2
            },
            'question': {
                'words': 200,
                'tokens': 500,
                'cost_usd': 0.10,
                'time_min': 1
            }
        }
        
        base = estimates.get(intent, estimates['content_creation'])
        
        # Adjust based on clarity
        if clarity_score < 50:
            # Might need multiple iterations
            base['cost_usd'] *= 1.5
            base['time_min'] *= 1.5
        
        return base


if __name__ == '__main__':
    # Test the analyzer
    analyzer = EmailAnalyzer()

    # Test email 1: Clear request
    email1 = {
        'subject': 'Write an article about AI SEO tools for beginners',
        'snippet': 'Please create a comprehensive guide about AI SEO tools. Include Surfer SEO and Jasper. Target audience is beginners. Word count 2500 words.'
    }

    result1 = analyzer.analyze(email1)
    print("📧 Email 1: Clear Request")
    print(f"  Intent: {result1['intent']}")
    print(f"  Clarity: {result1['clarity_score']}/100")
    print(f"  Action: {result1['action']}")
    print(f"  Questions: {len(result1['questions'])}")
    print()

    # Test email 2: Unclear request
    email2 = {
        'subject': 'Write something',
        'snippet': 'Can you write content?'
    }

    result2 = analyzer.analyze(email2)
    print("📧 Email 2: Unclear Request")
    print(f"  Intent: {result2['intent']}")
    print(f"  Clarity: {result2['clarity_score']}/100")
    print(f"  Action: {result2['action']}")
    print(f"  Questions: {result2['questions']}")
    print()
