"""
Specialist Agent - RAG-powered explanations and learning resources.
"""
from typing import Dict, List, Optional


class SpecialistAgent:
    """
    Retrieves explanations and learning resources from ChromaDB.
    """
    
    def __init__(self, chroma_client=None):
        """Initialize with ChromaDB client and Gemini model"""
        self.chroma_client = chroma_client
        
        # Initialize Gemini for generating simple explanations
        self.model = None
        try:
            import google.generativeai as genai
            from config import GEMINI_API_KEY
            if GEMINI_API_KEY:
                genai.configure(api_key=GEMINI_API_KEY)
                self.model = genai.GenerativeModel("gemini-2.5-flash")
        except Exception as e:
            print(f"Warning: Gemini not available for learning content: {e}")
    
    def generate_learning_content(
        self,
        topic: str,
        question: str,
        role: str,
        user_answer: Optional[str] = None
    ) -> Dict[str, any]:
        """
        Generate comprehensive learning content for a topic.
        """
        try:
            # Query RAG for topic information
            # Query RAG for topic information
            rag_content = None
            if self.chroma_client:
                try:
                    # 1. Try specific query
                    query_text = f"{topic} {question}"
                    print(f"DEBUG: Querying RAG (Specific): '{query_text}'")
                    results = self.chroma_client.query(query_text=query_text, n_results=2)
                    
                    # 2. Fallback to broad topic query if no results
                    if not results or len(results) == 0:
                        print(f"DEBUG: Specific query failed. Retrying with broad topic: '{topic}'")
                        results = self.chroma_client.query(query_text=topic, n_results=2)

                    if results and len(results) > 0:
                        rag_content = results[0].get('metadata', {})
                        print(f"DEBUG: Found RAG content: {rag_content.get('concept', 'No concept')}")
                    else:
                         print("DEBUG: No RAG results found after retries.")
                except Exception as e:
                    print(f"RAG query error: {e}")
            else:
                 print("DEBUG: Chroma client is None")
            
            # Fallback to web search if RAG has no results
            if not rag_content or not rag_content.get('explanation'):
                # print(f"  → RAG insufficient for '{topic}', using web search fallback")
                try:
                    from utils.web_search import search_web_simple
                    web_results = search_web_simple(f"{topic} {role} tutorial", num_results=3)
                    
                    # Create basic content from web search
                    rag_content = {
                        'topic': topic,
                        'concept': topic.title(),
                        'explanation': f"{topic.title()} is an important concept in software development.",
                        'example': f"Many professionals use {topic} in their daily work.",
                        'code_example': '',
                        'resources': web_results
                    }
                except Exception as e:
                    print(f"Web search fallback error: {e}")
            
            # Use Gemini to create beginner-friendly explanation
            if self.model and rag_content:
                explanation = self._generate_gemini_explanation(
                    topic=topic,
                    question=question,
                    role=role,
                    rag_data=rag_content,
                    user_answer=user_answer
                )
            elif rag_content:
                # Use RAG content directly if Gemini unavailable
                explanation = {
                    'topic': rag_content.get('topic', topic),
                    'concept': rag_content.get('concept', topic.title()),
                    'explanation': rag_content.get('explanation', ''),
                    'example': rag_content.get('example', ''),
                    'code_example': rag_content.get('code_example', ''),
                    'resources': self._parse_resources(rag_content.get('resources', '[]'))
                }
            else:
                # Fallback to generic explanation
                explanation = self._fallback_learning_content(topic, role)
            
            return explanation

        except Exception as e:
            print(f"CRITICAL ERROR in generate_learning_content: {e}")
            import traceback
            traceback.print_exc()
            return self._fallback_learning_content(topic, role)
    
    def _generate_gemini_explanation(
        self,
        topic: str,
        question: str,
        role: str,
        rag_data: Dict,
        user_answer: Optional[str]
    ) -> Dict[str, any]:
        """Use Gemini to enhance RAG content into beginner-friendly explanation"""
        import json
        
        # Extract RAG information
        rag_explanation = rag_data.get('explanation', '')
        rag_example = rag_data.get('example', '')
        rag_code = rag_data.get('code_example', '')
        
        prompt = f"""You are a patient technical mentor helping someone preparing for a {role.replace('_', ' ')} interview.

They were asked: "{question}"
Topic: {topic}

{f'They answered: "{user_answer}" (which shows they need help understanding this)' if user_answer else ''}

Using this reference information:
{rag_explanation}

Real-world example: {rag_example}

Create a SHORT, SIMPLE explanation (max 150 words) that:
1. Explains the concept like they're learning it for the first time
2. Includes why it matters for {role.replace('_', ' ')} work
3. Uses encouraging, friendly tone
4. Avoids jargon unless you explain it

Keep it concise and practical!"""

        try:
            response = self.model.generate_content(prompt)
            explanation_text = response.text.strip()
            
            return {
                'topic': rag_data.get('topic', topic),
                'concept': rag_data.get('concept', topic.title()),
                'explanation': explanation_text,
                'example': rag_example,
                'code_example': rag_code,
                'resources': self._parse_resources(rag_data.get('resources', '[]'))
            }
        except Exception as e:
            print(f"Gemini explanation error: {e}")
            # Fall back to RAG content
            return {
                'topic': rag_data.get('topic', topic),
                'concept': rag_data.get('concept', topic.title()),
                'explanation': rag_explanation,
                'example': rag_example,
                'code_example': rag_code,
                'resources': self._parse_resources(rag_data.get('resources', '[]'))
            }
    
    def _parse_resources(self, resources_json: str) -> List[Dict]:
        """Parse JSON resources string"""
        import json
        try:
            return json.loads(resources_json) if isinstance(resources_json, str) else resources_json
        except:
            return []
    
    def _fallback_learning_content(self, topic: str, role: str) -> Dict:
        """Fallback when RAG/Gemini unavailable"""
        return {
            'topic': topic,
            'concept': topic.title(),
            'explanation': f"{topic.title()} is an important concept for {role.replace('_', ' ')} roles. It's fundamental to writing efficient, maintainable code.",
            'example': f"Many successful companies rely on strong {topic} skills in their development teams.",
            'code_example': '',
            'resources': [
                {'title': f'{topic.title()} Tutorial', 'url': f'https://www.google.com/search?q={topic}+tutorial'},
                {'title': 'Documentation', 'url': f'https://www.google.com/search?q={topic}+documentation'}
            ]
        }

    

    def get_topic_resources(self, topic: str, role: str) -> List[Dict]:
        """
        Retrieve learning resources for a specific topic from RAG.
        Returns list of verified free resources with URLs.
        
        Args:
            topic: The topic/skill to get resources for
            role: Target job role
            
        Returns:
            List of {title, url, description} dictionaries
        """
        resources = []
        
        if not self.chroma_client:
            return self._fallback_topic_resources(topic)
        
        try:
            # Query RAG for this specific topic
            results = self.chroma_client.query(query_text=topic, n_results=3)
            
            if results and len(results) > 0:
                for result in results:
                    metadata = result.get('metadata', {})
                    
                    # Extract resources from metadata
                    if 'resources' in metadata:
                        resource_data = metadata['resources']
                        
                        # Parse if it's a JSON string
                        if isinstance(resource_data, str):
                            import json
                            import re
                            try:
                                resource_list = json.loads(resource_data)
                            except:
                                # Fallback: Try to parse "Title (URL)" format from CSV
                                # Pattern finds "Title (http...)" pairs
                                matches = re.findall(r'([^;(]+)\s*\((https?://[^)]+)\)', resource_data)
                                if matches:
                                    resource_list = [{'title': m[0].strip(), 'url': m[1].strip()} for m in matches]
                                else:
                                    resource_list = []
                        else:
                            resource_list = resource_data if isinstance(resource_data, list) else []
                        
                        # Add each resource
                        for res in resource_list:
                            if isinstance(res, dict) and 'url' in res:
                                resources.append({
                                    'title': res.get('title', topic),
                                    'url': res.get('url', ''),
                                    'description': metadata.get('concept', f'Learn about {topic}')
                                })
            
            # If we got resources, return them
            if resources:
                return resources[:5]  # Top 5
        
        except Exception as e:
            print(f"Error retrieving topic resources: {e}")
        
        # Fallback if no resources found
        return self._fallback_topic_resources(topic)
    
    def _fallback_topic_resources(self, topic: str) -> List[Dict]:
        """Fallback resources when RAG has no data"""
        return [
            {
                'title': f'{topic.title()} - MDN Web Docs',
                'url': f'https://developer.mozilla.org/en-US/search?q={topic.replace(" ", "+")}',
                'description': 'Official documentation and tutorials'
            },
            {
                'title': f'{topic.title()} - freeCodeCamp',
                'url': f'https://www.freecodecamp.org/news/search/?query={topic.replace(" ", "+")}',
                'description':  'Free coding tutorials and guides'
            },
            {
                'title': f'{topic.title()} - W3Schools',
                'url': f'https://www.w3schools.com/{topic.replace(" ", "_").lower()}/',
                'description': 'Interactive tutorials and examples'
            }
        ]

    def explain_concept(
        self,
        query: str,
        topic: str,
        role: str,
        max_results: int = 3
    ) -> Dict[str, any]:
        """
        Retrieve explanation for a concept from knowledge base.
        
        Args:
            query: User's question/doubt
            topic: Current topic being discussed
            role: Target job role
            max_results: Maximum number of results to return
            
        Returns:
            Dictionary with explanation and resources
        """
        if not self.chroma_client:
            return self._fallback_explanation(topic)
        
        try:
            # Query ChromaDB for relevant explanations
            from rag.chroma_client import query_knowledge
            results = query_knowledge(
                query=query,
                role=role,
                n_results=max_results
            )
            
            if results and len(results) > 0:
                return {
                    "explanation": results[0].get("explanation", ""),
                    "learning_resources": results[0].get("learning_resources", []),
                    "related_concepts": [r.get("skill", "") for r in results[1:]]
                }
        except Exception as e:
            print(f"Error querying knowledge base: {e}")
        
        return self._fallback_explanation(topic)
    
    def _fallback_explanation(self, topic: str) -> Dict:
        """Provide a generic explanation if RAG fails"""
        return {
            "explanation": f"{topic} is an important concept in software development. Let me help you understand it better.",
            "learning_resources": [
                f"Search for '{topic} tutorial' on freeCodeCamp",
                f"Check the official documentation for {topic}",
                "Watch YouTube tutorials for practical examples"
            ],
            "related_concepts": []
        }
    
    def get_learning_path(
        self,
        weak_topics: List[str],
        role: str,
        experience_level: str
    ) -> List[Dict]:
        """
        Generate a learning path for improvement.
        
        Args:
            weak_topics: Topics where candidate scored poorly
            role: Target job role
            experience_level: Current experience level
            
        Returns:
            Ordered list of learning resources
        """
        if not self.chroma_client:
            return self._fallback_learning_path(weak_topics)
        
        try:
            from rag.chroma_client import get_resources_for_topics
            resources = get_resources_for_topics(
                topics=weak_topics,
                role=role,
                level=experience_level
            )
            return resources
        except Exception as e:
            print(f"Error getting learning path: {e}")
            return self._fallback_learning_path(weak_topics)
    
    def _fallback_learning_path(self, topics: List[str]) -> List[Dict]:
        """Provide generic learning resources"""
        resources = []
        for topic in topics:
            resources.append({
                "topic": topic,
                "title": f"Learn {topic}",
                "url": f"https://www.google.com/search?q={topic.replace(' ', '+')}+tutorial",
                "type": "tutorial",
                "priority": "high"
            })
        return resources
    
    def format_explanation_for_user(
        self,
        explanation_data: Dict,
        conversational: bool = True
    ) -> str:
        """
        Format explanation in a user-friendly way.
        
        Args:
            explanation_data: Explanation dictionary
            conversational: Whether to use conversational tone
            
        Returns:
            Formatted explanation text
        """
        explanation = explanation_data.get("explanation", "")
        resources = explanation_data.get("learning_resources", [])
        
        if conversational:
            response = f"Let me explain:\n\n{explanation}\n\n"
            if resources:
                response += "To learn more, check out:\n"
                for i, resource in enumerate(resources[:3], 1):
                    response += f"{i}. {resource}\n"
        else:
            response = explanation
            if resources:
                response += f"\n\nResources: {', '.join(resources[:3])}"
        
        return response
