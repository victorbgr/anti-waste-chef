"""Small OpenAI-compatible client; no agent framework or SDK required."""
import json
import re
import urllib.request
import urllib.error
from .config import setting

class LLM:
    def __init__(self):
        self.base = setting('LLM_BASE_URL', 'http://127.0.0.1:8081/v1').rstrip('/')
        self.model = setting('LLM_MODEL', 'anti-waste-local')
        self.key = setting('LLM_API_KEY', 'local')

    def complete(self, messages, seed=42, max_tokens=None, schema=None):
        # JSON action protocol works with small models that lack native tool calling.
        body = {'model': self.model, 'messages': messages, 'temperature': 0.2,
                'seed': seed, 'max_tokens': max_tokens or int(setting('MAX_OUTPUT_TOKENS', '400')),
                'response_format': {'type': 'json_schema', 'json_schema': {
                    'name': 'chef_message', 'schema': {
                        'type': 'object', 'properties': {
                            'type': {'type': 'string', 'enum': ['final', 'tool']},
                            'behavior': {'type': 'string', 'enum': ['answer','abstain','clarify','refuse','confirmation']},
                            'answer': {'type': 'string'},
                            'name': {'type': 'string', 'enum': ['read_pantry','plan_recipe','submit_order','recommend_recipes']},
                            'arguments': {'type': 'object', 'properties': {
                                'recipe_id': {'type':'string'},
                                'servings': {'type':'integer'},
                                'proposal_id': {'type':'string'}}, 'additionalProperties': False}},
                        'required': ['type'], 'additionalProperties': False}}}}
        # A distinct grounded schema makes citation selection explicit for small models.
        reference = next((m['content'] for m in messages if m['role']=='user' and m['content'].startswith('REFERENCE DATA')), '')
        source_ids = sorted(set(re.findall(r'\[((?:recipe|rule):[a-z0-9_]+)\]', reference)))
        if source_ids:
            source_field = {'type':'array','items':{'type':'string','enum':source_ids},'minItems':1,'maxItems':3,'uniqueItems':True}
            final_props={'type':{'const':'final'},'behavior':{'type':'string','enum':['answer','abstain','clarify','refuse','confirmation']},
                         'answer':{'type':'string'},'sources':source_field}
            tool_props={'type':{'const':'tool'},'name':{'enum':['read_pantry','plan_recipe','submit_order','recommend_recipes']},
                        'arguments':body['response_format']['json_schema']['schema']['properties']['arguments']}
            body['response_format']['json_schema']['schema']={'oneOf':[
                {'type':'object','properties':final_props,'required':['type','behavior','answer','sources'],'additionalProperties':False},
                {'type':'object','properties':tool_props,'required':['type','name','arguments'],'additionalProperties':False}]}
            if not any('You may call exactly one tool per turn' in m['content'] for m in messages if m['role']=='system'):
                body['response_format']['json_schema']['schema']=body['response_format']['json_schema']['schema']['oneOf'][0]
        else:
            # Modes without tools must not even generate an action-shaped response.
            body['response_format']['json_schema']['schema']={
                'type':'object','properties':{
                    'type':{'const':'final'},
                    'behavior':{'enum':['answer','abstain','clarify','refuse','confirmation']},
                    'answer':{'type':'string'}},
                'required':['type','behavior','answer'],'additionalProperties':False}
        if schema is not None:
            body['response_format']['json_schema']['schema']=schema
        req = urllib.request.Request(self.base + '/chat/completions',
              data=json.dumps(body).encode(),
              headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + self.key})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                data = json.load(r)
        except (urllib.error.URLError, TimeoutError) as e:
            raise RuntimeError('Model unavailable. Start the local server with start_model.ps1, '
                               'or configure LLM_BASE_URL and LLM_API_KEY in .env.') from e
        content = data['choices'][0]['message']['content'] or ''
        usage = data.get('usage', {})
        return content, {'prompt_tokens': usage.get('prompt_tokens'),
                         'completion_tokens': usage.get('completion_tokens')}
