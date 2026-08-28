import requests
from minsearch import Index


def load_faq_data():
    docs_url = 'https://datatalks.club/faq/json/courses.json'
    response = requests.get(docs_url)
    courses_raws = response.json()
    courses_raws

    documents = []
    url_prefix = 'https://datatalks.club/faq'

    for raw in courses_raws:
        course_url = f"{url_prefix}{raw['path']}"
        course_response = requests.get(course_url)
        course_response.raise_for_status()
        course_data = course_response.json()
        documents.extend(course_data)

    return documents

def build_index(documents):
    index = Index(
        text_fields=['section','question','answer'],
        keyword_fields=['course']
    )
    index.fit(documents)

    return index


