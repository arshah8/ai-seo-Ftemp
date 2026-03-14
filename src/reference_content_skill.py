#!/usr/bin/env python
"""
Reference Content Processing Skill
Analyzes reference content provided by user for style, tone, and structure matching
"""

import re
from typing import Dict, List, Optional

class ReferenceContentAnalyzer:
    """Analyze reference content for style matching"""
    
    def __init__(self):
        pass
    
    def analyze(self, reference_content: str) -> Dict:
        """
        Analyze reference content
        
        Args:
            reference_content: Text content to analyze
        
        Returns:
            Dict with style analysis
        """
        if not reference_content:
            return {
                'available': False,
                'error': 'No reference content provided'
            }
        
        # Analyze various aspects
        word_count = self._count_words(reference_content)
        reading_level = self._estimate_reading_level(reference_content)
        tone = self._analyze_tone(reference_content)
        structure = self._analyze_structure(reference_content)
        keywords = self._extract_keywords(reference_content)
        style_markers = self._identify_style_markers(reference_content)
        
        return {
            'available': True,
            'word_count': word_count,
            'reading_level': reading_level,
            'tone': tone,
            'structure': structure,
            'keywords': keywords,
            'style_markers': style_markers,
            'recommendations': self._generate_recommendations(word_count, reading_level, tone, structure)
        }
    
    def _count_words(self, text: str) -> Dict:
        """Count words and estimate reading time"""
        words = text.split()
        word_count = len(words)
        reading_time_min = word_count / 200  # Average reading speed
        
        return {
            'total': word_count,
            'reading_time_min': round(reading_time_min, 1),
            'category': 'short' if word_count < 500 else 'medium' if word_count < 2000 else 'long'
        }
    
    def _estimate_reading_level(self, text: str) -> str:
        """Estimate reading level (simplified Flesch-Kincaid)"""
        sentences = text.count('.') + text.count('!') + text.count('?')
        words = len(text.split())
        syllables = self._count_syllables(text)
        
        if sentences == 0:
            return 'unknown'
        
        # Simplified score
        score = 206.835 - 1.015 * (words / sentences) - 84.6 * (syllables / words)
        
        if score >= 80:
            return 'elementary'
        elif score >= 60:
            return 'high_school'
        elif score >= 40:
            return 'college'
        else:
            return 'professional'
    
    def _count_syllables(self, text: str) -> int:
        """Estimate syllable count"""
        # Simplified syllable counting
        vowels = 'aeiouy'
        count = 0
        for word in text.lower().split()[:100]:  # Sample first 100 words
            prev_vowel = False
            for char in word:
                is_vowel = char in vowels
                if is_vowel and not prev_vowel:
                    count += 1
                prev_vowel = is_vowel
        return count
    
    def _analyze_tone(self, text: str) -> Dict:
        """Analyze tone of content"""
        text_lower = text.lower()
        
        # Tone indicators
        formal_words = ['therefore', 'however', 'thus', 'consequently', 'moreover']
        casual_words = ['hey', 'cool', 'awesome', 'yeah', 'gonna', 'wanna']
        technical_words = ['algorithm', 'implementation', 'optimization', 'framework', 'api']
        emotional_words = ['love', 'hate', 'amazing', 'terrible', 'fantastic']
        
        formal_score = sum(1 for word in formal_words if word in text_lower)
        casual_score = sum(1 for word in casual_words if word in text_lower)
        technical_score = sum(1 for word in technical_words if word in text_lower)
        emotional_score = sum(1 for word in emotional_words if word in text_lower)
        
        # Determine dominant tone
        scores = {
            'formal': formal_score,
            'casual': casual_score,
            'technical': technical_score,
            'emotional': emotional_score
        }
        
        dominant = max(scores, key=scores.get) if max(scores.values()) > 0 else 'neutral'
        
        return {
            'dominant': dominant,
            'scores': scores,
            'confidence': 'high' if scores[dominant] > 3 else 'medium' if scores[dominant] > 1 else 'low'
        }
    
    def _analyze_structure(self, text: str) -> Dict:
        """Analyze content structure"""
        # Check for headings
        headings = len(re.findall(r'^#{1,6}\s+', text, re.MULTILINE))
        
        # Check for lists
        bullet_lists = len(re.findall(r'^[\s]*[-*•]\s+', text, re.MULTILINE))
        number_lists = len(re.findall(r'^\s*\d+\.\s+', text, re.MULTILINE))
        
        # Check for code blocks
        code_blocks = len(re.findall(r'```', text))
        
        # Check for tables
        tables = len(re.findall(r'\|.*\|', text))
        
        # Check for paragraphs
        paragraphs = len(re.findall(r'\n\n+', text))
        
        return {
            'has_headings': headings > 0,
            'heading_count': headings,
            'has_lists': bullet_lists > 0 or number_lists > 0,
            'bullet_lists': bullet_lists,
            'numbered_lists': number_lists,
            'has_code': code_blocks > 0,
            'code_blocks': code_blocks // 2,  # Opening and closing
            'has_tables': tables > 0,
            'table_count': tables // 3,  # Approximate
            'paragraph_count': paragraphs,
            'structure_score': self._calculate_structure_score(headings, bullet_lists, paragraphs)
        }
    
    def _calculate_structure_score(self, headings: int, lists: int, paragraphs: int) -> int:
        """Calculate structure quality score (0-100)"""
        score = 0
        
        # Good heading usage
        if 3 <= headings <= 10:
            score += 30
        elif headings > 0:
            score += 15
        
        # List usage
        if lists > 0:
            score += 20
        
        # Paragraph structure
        if 5 <= paragraphs <= 50:
            score += 30
        elif paragraphs > 0:
            score += 15
        
        return min(score, 100)
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract key topics/phrases"""
        # Simple keyword extraction
        words = text.lower().split()
        
        # Remove common words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        filtered = [w for w in words if w not in stop_words and len(w) > 3]
        
        # Count frequency
        freq = {}
        for word in filtered:
            freq[word] = freq.get(word, 0) + 1
        
        # Get top keywords
        sorted_keywords = sorted(freq.items(), key=lambda x: x[1], reverse=True)
        
        return [kw for kw, count in sorted_keywords[:10] if count > 1]
    
    def _identify_style_markers(self, text: str) -> Dict:
        """Identify specific style markers"""
        markers = {
            'uses_first_person': bool(re.search(r'\b(I|me|my|we|our)\b', text, re.IGNORECASE)),
            'uses_second_person': bool(re.search(r'\b(you|your)\b', text, re.IGNORECASE)),
            'uses_questions': bool(re.search(r'\?', text)),
            'uses_examples': bool(re.search(r'(for example|e\.g\.|such as)', text, re.IGNORECASE)),
            'uses_data': bool(re.search(r'\d+%', text)) or bool(re.search(r'\$\d+', text)),
            'has_call_to_action': bool(re.search(r'(contact us|learn more|get started|sign up)', text, re.IGNORECASE)),
            'has_introduction': len(text) > 100 and text[:100].lower().find('introduction') == -1,
            'has_conclusion': text[-100:].lower().find('conclusion') != -1 or text[-100:].lower().find('summary') != -1
        }
        
        return markers
    
    def _generate_recommendations(self, word_count: Dict, reading_level: str, 
                                 tone: Dict, structure: Dict) -> List[str]:
        """Generate recommendations for matching style"""
        recommendations = []
        
        # Word count recommendation
        if word_count['category'] == 'short':
            recommendations.append(f"Keep content concise (around {word_count['total']} words)")
        elif word_count['category'] == 'long':
            recommendations.append(f"Provide comprehensive coverage ({word_count['total']}+ words)")
        
        # Reading level
        recommendations.append(f"Match {reading_level} reading level")
        
        # Tone
        if tone['dominant'] != 'neutral':
            recommendations.append(f"Use {tone['dominant']} tone")
        
        # Structure
        if structure['has_headings']:
            recommendations.append(f"Use clear headings (reference has {structure['heading_count']})")
        if structure['has_lists']:
            recommendations.append("Include bulleted/numbered lists")
        if structure['has_code']:
            recommendations.append("Include code examples")
        
        return recommendations


def extract_reference_from_email(email_text: str) -> Optional[str]:
    """Extract reference content from email"""
    # Look for common patterns
    patterns = [
        r'reference:\s*(.+?)(?=\n\n|$)',
        r'similar to:\s*(.+?)(?=\n\n|$)',
        r'like this:\s*(.+?)(?=\n\n|$)',
        r'example:\s*(.+?)(?=\n\n|$)',
        r'```(.+?)```',  # Code blocks
    ]
    
    for pattern in patterns:
        match = re.search(pattern, email_text, re.IGNORECASE | re.DOTALL)
        if match:
            return match.group(1).strip()
    
    return None


if __name__ == '__main__':
    # Test the analyzer
    analyzer = ReferenceContentAnalyzer()
    
    # Test with sample content
    reference = """
# Introduction to AI SEO Tools

AI SEO tools are revolutionizing how we optimize content. Here's what you need to know:

## Key Benefits

- Save time on keyword research
- Improve content quality
- Get data-driven insights

## Example Tools

1. Surfer SEO - Content optimization
2. Jasper AI - Content generation
3. Clearscope - Content grading

For example, Surfer SEO analyzes top-ranking pages and provides specific recommendations.

**Conclusion**: AI tools are essential for modern SEO.
"""
    
    result = analyzer.analyze(reference)
    
    print("📄 Reference Content Analysis")
    print("=" * 50)
    print(f"Available: {result['available']}")
    print(f"Word Count: {result['word_count']['total']} ({result['word_count']['category']})")
    print(f"Reading Level: {result['reading_level']}")
    print(f"Tone: {result['tone']['dominant']} ({result['tone']['confidence']} confidence)")
    print(f"Structure Score: {result['structure']['structure_score']}/100")
    print(f"Keywords: {', '.join(result['keywords'][:5])}")
    print()
    print("Recommendations:")
    for rec in result['recommendations']:
        print(f"  - {rec}")
