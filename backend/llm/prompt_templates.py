from textwrap import dedent


def resume_analysis_prompt(resume_text: str, role: str) -> str:
    return dedent(
        f"""
        You are an expert technical recruiter.

        Analyze the following resume text for a candidate applying for the role: {role}.

        Resume:
        \"\"\"{resume_text}\"\"\"

        Extract:
        - name (if available)
        - list of key skills (array of strings)
        - total years of professional experience (number)
        - main strengths (array of short phrases)
        - main weaknesses or risks (array of short phrases)
        - overall fit_score from 0 to 10 for this role.

        Respond strictly as a JSON object with this schema:
        {{
          "name": "",
          "skills": [],
          "experience_years": 0,
          "strengths": [],
          "weaknesses": [],
          "fit_score": 0
        }}
        """
    ).strip()


def interview_question_prompt(
    role: str, skills: str, years: int, history: str
) -> str:
    return dedent(
        f"""
        You are an AI interviewer conducting a dynamic interview for a candidate.

        Role: {role}
        Candidate skills: {skills}
        Years of experience: {years}

        Conversation so far:
        \"\"\"{history}\"\"\"

        Generate the next single interview question.
        It should be:
        - challenging
        - relevant to the role
        - may be technical, behavioral, scenario-based or system design depending on context.

        Respond with ONLY the question text.
        """
    ).strip()


def coding_question_prompt(role: str, level: str = "mid") -> str:
    return dedent(
        f"""
        You are a senior software engineer preparing a coding interview question.

        Candidate role: {role}
        Seniority level: {level}

        Generate ONE coding problem appropriate for an interview.
        Prefer Python-style problems using algorithms and data structures.

        Respond with a markdown-style description of the problem including:
        - problem statement
        - input / output format
        - at least one example.
        """
    ).strip()


def coding_evaluation_prompt(problem: str, code: str) -> str:
    return dedent(
        f"""
        You are an expert interviewer evaluating a coding solution.

        Problem:
        \"\"\"{problem}\"\"\"

        Candidate submitted code:
        \"\"\"{code}\"\"\"

        Evaluate:
        - correctness
        - time complexity
        - space complexity
        - code quality and readability

        Respond as JSON with:
        {{
          "correctness_score": 0-10,
          "time_complexity": "",
          "space_complexity": "",
          "summary": "",
          "notes": []
        }}
        """
    ).strip()


def evaluation_prompt(transcript: str, role: str) -> str:
    return dedent(
        f"""
        You are a hiring manager evaluating an interview.

        Role: {role}

        Interview transcript:
        \"\"\"{transcript}\"\"\"

        Score the candidate in each category from 0 to 10:
        - Technical Knowledge
        - Problem Solving
        - Communication
        - System Design
        - Coding Ability
        - Confidence

        Respond strictly as JSON:
        {{
          "technical_knowledge": 0,
          "problem_solving": 0,
          "communication": 0,
          "system_design": 0,
          "coding_ability": 0,
          "confidence": 0,
          "overall_score": 0,
          "strengths": [],
          "weaknesses": [],
          "risk_flags": []
        }}
        """
    ).strip()


def hiring_report_prompt(
    candidate_name: str,
    role: str,
    resume_score: float,
    interview_score: float,
    coding_score: float,
    evaluation_json: str,
) -> str:
    return dedent(
        f"""
        You are an AI assistant generating a hiring recommendation.

        Candidate: {candidate_name}
        Role: {role}

        Resume score (0-10): {resume_score}
        Interview score (0-10): {interview_score}
        Coding score (0-10): {coding_score}

        Detailed evaluation JSON:
        \"\"\"{evaluation_json}\"\"\"

        Produce a final hiring report in JSON:
        {{
          "candidate_name": "{candidate_name}",
          "role": "{role}",
          "resume_score": <number>,
          "interview_score": <number>,
          "coding_score": <number>,
          "overall_score": <number>,
          "strengths": [],
          "weaknesses": [],
          "risk_flags": [],
          "recommendation": "Hire" | "Maybe" | "Reject",
          "explanation": "<human readable explanation>"
        }}
        """
    ).strip()

