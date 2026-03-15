from typing import Any, Dict, List


class RankingAgent:
    """Simple ranking logic combining scores."""

    def rank_candidates(self, candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Each candidate dict should contain:
        - id
        - name
        - role
        - resume_score
        - interview_score
        - coding_score
        """
        def overall(c: Dict[str, Any]) -> float:
            rs = float(c.get("resume_score") or 0)
            is_ = float(c.get("interview_score") or 0)
            cs = float(c.get("coding_score") or 0)
            # simple weighted average: resume 30%, interview 40%, coding 30%
            return rs * 0.3 + is_ * 0.4 + cs * 0.3

        ranked = []
        for c in candidates:
            score = overall(c)
            out = dict(c)
            out["overall_score"] = score
            ranked.append(out)
        ranked.sort(key=lambda x: x["overall_score"], reverse=True)
        return ranked

