import unittest

from src.schemas import ResumeProfile


class ResumeParserScaffoldTests(unittest.TestCase):
    def test_resume_profile_contains_only_career_fields(self):
        profile = ResumeProfile(
            skills=["Python"],
            experience_years=3,
            projects=["Job search app"],
            education=["BSc Computer Science"],
            preferred_roles=["Data Analyst"],
        )

        self.assertEqual(profile.skills, ["Python"])
        self.assertNotIn("age", ResumeProfile.model_fields)
        self.assertNotIn("address", ResumeProfile.model_fields)


if __name__ == "__main__":
    unittest.main()
