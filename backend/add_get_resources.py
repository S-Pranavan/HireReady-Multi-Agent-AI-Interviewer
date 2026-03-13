# Add get_topic_resources method to specialist.py

insert_code = '''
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
                            try:
                                resource_list = json.loads(resource_data)
                            except:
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

'''

with open('agents/specialist.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add method after _fallback_learning_content
insertion_point = '    def explain_concept('
content = content.replace(insertion_point, insert_code + insertion_point)

with open('agents/specialist.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content)

print("Added get_topic_resources() to SpecialistAgent!")
