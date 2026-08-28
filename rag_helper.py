

INSTRUCTIONS = """
Your task is to answer questions from the course participants
based on the provided context.

Use the context to find relevant information and provide accurate
answers. If the answer is not found in the context,
respond with "I don't know."
"""


USER_PROMPT_TEMPLATE = """

Question:
{question}

Context:
{context}
"""

class RAGBase:
    def __init__(
            self,
            index,
            client,
            instructions = INSTRUCTIONS,
            user_prompt_template = USER_PROMPT_TEMPLATE,
            course="llm-zoomcamp",
            model="deepseek-v4-flash"
            ):
                self.index = index
                self.client = client
                self.instructions = instructions
                self.course = course
                self.user_prompt_template = user_prompt_template
                self.model = model


    def search(self,question,course = 'llm-zoomcamp'):
        filter_dict = {'course':course}
        boost_dict = {'question':2.0,'section':0.5}

        return self.index.search(
            query = question,
            filter_dict=filter_dict,
            boost_dict=boost_dict,
            num_results=3,
        )


    def build_context(self,search_result):
        lines = []

        for doc in search_result:
            lines.append(doc['section'])
            lines.append('Q:'+doc['question'])
            lines.append('A:'+doc['answer'])
            lines.append('')

        return '/n'.join(lines).strip() 



    def build_prompt(self,question,search_result):
        context = self.build_context(search_result)
        prompt = self.user_prompt_template.format(
            question = question,
            context = context
        )
        return prompt.strip()



    def llm(self,user_prompt):

        messages = [
            {"role": "system", "content": self.instructions},
            {"role": "user", "content": user_prompt},
        ]

        response = self.client.chat.completions.create(
        model=self.model,
        messages=messages
        )
        return response.choices[0].message.content



    def rag(self,question):
        search_result = self.search(question)
        prompt = self.build_prompt(question,search_result)
        answer = self.llm(prompt)
        return answer