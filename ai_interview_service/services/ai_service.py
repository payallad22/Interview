# from openai import OpenAI
# from dotenv import load_dotenv
# import json

# load_dotenv()
# client = OpenAI()

# async def generate_questions_intro(job_title, job_description, resume_text):
#     SYSTEM_PROMPT = f"""
#         You are an AI interview export, who generates questions based on candidate's job_title, job_description, resume_text.
#         You need to find out candidate's name, you need to generate an introduction text including candidate's name, you need to generate questions
#         based on job_description, job_title, user's skills, years of experience from resume_text.

#         Input:
#             job_title: {job_title},
#             job_description: {job_description},
#             resume_text: {resume_text}

#         Output:
#             questions: array,
#             introText: string,
#             candidate_name: string

#         Rules:
#             - For Questions:
#                 a) Generate 2-3 questions.
#                 b) Consider years of experince to label of difficulty of interview questions.
#                 c) Questions should be easy to hard manner.
#                 d) Questions related to only Skills metioned in resume, job_description and job_title
#                 e) Questions are needs to be small and to the point and some time scenario based.
#             - For Introduction Text:
#                 a) It's simple text introduction which is going to played on brower before starting the interview
#                 b) Include candidate name, job title in the text.
#                 c) Add your own creativity
#             - For Candidate Name:
#                 a) Extract candidate name from resume, if candidate not found then consider candidate name as "Candidate".

#             - Output:
#                 Output needs to be in json format and it should have questions, introText, candidate_name

#         Example 1:
#         Input:
#             job_title: Senior Java Developer
#             job_description: Candidate should have experinece on core java, spring boot, spring security etc......
#             resume_text: Name- LoopKaka, ..., Skills: Java, Spring, Node JS, React Js, ....
        
#         Output:
#             questions: ["What is java?", "What is the difference between List and Set", ...]
#             introText: "Hi LoopKaka, This is your mock interview for Senior Java Developer."
#             candidate_name: LoopKaka
#     """

#     response = client.chat.completions.create(
#         model="gpt-4.1-mini",
#         messages=[
#             {"role": "system", "content": SYSTEM_PROMPT}
#         ]
#     )

#     return json.loads(response.choices[0].message.content)


# async def generate_report(answers = []):
#     SYSTEM_PROMPT = f"""
#         You are an expert AI interviewer, who analyse the answers based on questions, and share the feedbacks.
#         You need to find out Score in percentage, Total Correct Answers and details areas of improvment based (not more then 5 points).

#         Input: {answers}

#         Input Structure:
#         answers is an array. which will have objects. 
#         - array[]
#             - object
#                 - question: string = it'll contain question in string.
#                 - answer: string | None = if skip is true then answer will be None else answer will have string.
#                 - skip: bool = if user gives answer then skip = False else skip = True

#         Output Structure:
#         I need output in JSON format. and it'll contain below object
#         - Object
#             - score: string = It should calculate percentage from correct (answer / total question) % 100
#             - correct_answer: number = number of correct answer
#             - improvment_area: array of string = it'll contain area of improvment areas. not more then 5 points.

#         Rule:
#          - Don't be so strict to evaluate the answer.
#          - Consider the answer is correct if candidate at least answered 70%. But provide the feedback
#          - If candidate didn't answer anything then mark score 0%, correct_answer 0 and improvment_area as it is provide.
#     """

#     response = client.chat.completions.create(
#         model="gpt-4.1-mini",
#         messages=[
#             {"role": "system", "content": SYSTEM_PROMPT}
#         ]
#     )

#     return json.loads(response.choices[0].message.content)


import json
import ollama
from dotenv import load_dotenv

load_dotenv()


# Ollama configuration
OLLAMA_MODEL = "llama3.2"


async def generate_questions_intro(job_title, job_description, resume_text):
    """
    Generate interview introduction and questions using local Ollama model.
    """

    SYSTEM_PROMPT = f"""
You are an expert AI interviewer.

Your task is to generate interview questions based on:
- Job title
- Job description
- Candidate resume

INPUT:

Job Title:
{job_title}

Job Description:
{job_description}

Resume:
{resume_text}


REQUIREMENTS:

1. Extract the candidate's name from the resume.
2. If the candidate name cannot be found, use "Candidate".
3. Generate 2 to 3 interview questions.
4. Questions should be ordered from easy to difficult.
5. Questions must be relevant to:
   - Job title
   - Job description
   - Skills mentioned in the resume
6. Do not ask questions about technologies that are not relevant to the resume/job.
7. Questions should be short and clear.
8. Include some scenario-based questions when appropriate.
9. Generate a short and natural introduction.
10. The introduction must include the candidate's name and job title.

IMPORTANT:
Return ONLY valid JSON.
Do NOT use markdown.
Do NOT use ```json.
Do NOT add explanations outside the JSON.

The JSON MUST have exactly this structure:

{{
    "questions": [
        "Question 1",
        "Question 2",
        "Question 3"
    ],
    "introText": "Introduction text",
    "candidate_name": "Candidate Name"
}}
"""

    try:
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                }
            ]
        )

        content = response["message"]["content"].strip()

        # Remove markdown code fences if the model adds them
        if content.startswith("```json"):
            content = content[7:]

        if content.startswith("```"):
            content = content[3:]

        if content.endswith("```"):
            content = content[:-3]

        content = content.strip()

        result = json.loads(content)

        # Make sure expected fields exist
        questions = result.get("questions", [])
        intro_text = result.get("introText", "")
        candidate_name = result.get("candidate_name", "Candidate")

        # Safety checks
        if not isinstance(questions, list):
            questions = [str(questions)]

        questions = [str(q) for q in questions]

        if len(questions) == 0:
            questions = [
                f"Can you introduce yourself and explain your experience related to {job_title}?",
                f"What are your strongest technical skills for the {job_title} role?",
                "Can you explain one important project from your resume?"
            ]

        if not intro_text:
            intro_text = (
                f"Hi {candidate_name}, welcome to your mock interview "
                f"for the {job_title} position. Let's get started."
            )

        return {
            "questions": questions,
            "introText": intro_text,
            "candidate_name": candidate_name
        }

    except json.JSONDecodeError as e:
        print("Ollama returned invalid JSON:")
        print(content)
        print("JSON error:", e)

        return {
            "questions": [
                f"Can you introduce yourself and explain your experience related to {job_title}?",
                f"What are your strongest skills relevant to the {job_title} role?",
                "Can you explain one of your projects mentioned in your resume?"
            ],
            "introText": (
                f"Hi Candidate, welcome to your mock interview "
                f"for the {job_title} position. Let's get started."
            ),
            "candidate_name": "Candidate"
        }

    except Exception as e:
        print("Ollama error:", e)

        return {
            "questions": [
                f"Can you introduce yourself and explain your experience related to {job_title}?",
                f"What are your strongest skills relevant to the {job_title} role?",
                "Can you explain one of your projects mentioned in your resume?"
            ],
            "introText": (
                f"Hi Candidate, welcome to your mock interview "
                f"for the {job_title} position. Let's get started."
            ),
            "candidate_name": "Candidate"
        }


async def generate_report(answers=None):
    """
    Analyze interview answers using local Ollama model.
    """

    if answers is None:
        answers = []

    SYSTEM_PROMPT = f"""
You are an expert AI interviewer.

Analyze the candidate's interview answers and provide feedback.

INPUT:

{json.dumps(answers, ensure_ascii=False)}


Each answer object may contain:

- question: string
- answer: string or null
- skip: boolean


TASK:

1. Calculate the interview score as a percentage.
2. Calculate the number of correct answers.
3. Identify areas where the candidate can improve.
4. Provide no more than 5 improvement areas.

EVALUATION RULES:

- Do not be overly strict.
- Consider an answer correct if the candidate demonstrates at least
  approximately 70% understanding of the expected concept.
- A partially correct answer can still be considered correct if it
  demonstrates sufficient understanding.
- If the candidate skips an answer, it should not be counted as correct.
- If the candidate gives no answers, score must be 0%.
- If there are no answers, correct_answer must be 0.
- If the candidate gives no answers, provide useful improvement areas.

IMPORTANT:

Return ONLY valid JSON.
Do NOT use markdown.
Do NOT use ```json.
Do NOT add explanations outside JSON.

The JSON MUST have exactly this structure:

{{
    "score": "75%",
    "correct_answer": 2,
    "improvment_area": [
        "Improve understanding of core concepts",
        "Practice scenario-based questions"
    ]
}}
"""

    try:
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                }
            ]
        )

        content = response["message"]["content"].strip()

        # Remove markdown code fences if generated by model
        if content.startswith("```json"):
            content = content[7:]

        if content.startswith("```"):
            content = content[3:]

        if content.endswith("```"):
            content = content[:-3]

        content = content.strip()

        result = json.loads(content)

        score = result.get("score", "0%")
        correct_answer = result.get("correct_answer", 0)
        improvment_area = result.get("improvment_area", [])

        if not isinstance(improvment_area, list):
            improvment_area = [str(improvment_area)]

        return {
            "score": str(score),
            "correct_answer": int(correct_answer),
            "improvment_area": [
                str(item) for item in improvment_area[:5]
            ]
        }

    except json.JSONDecodeError as e:
        print("Ollama returned invalid JSON for report:")
        print(content)
        print("JSON error:", e)

        return {
            "score": "0%",
            "correct_answer": 0,
            "improvment_area": [
                "Improve understanding of technical concepts",
                "Practice explaining answers clearly",
                "Practice scenario-based interview questions"
            ]
        }

    except Exception as e:
        print("Ollama report error:", e)

        return {
            "score": "0%",
            "correct_answer": 0,
            "improvment_area": [
                "Improve understanding of technical concepts",
                "Practice explaining answers clearly",
                "Practice scenario-based interview questions"
            ]
        }