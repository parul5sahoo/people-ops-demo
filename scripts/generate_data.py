# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Generates resume and top performer text files from relational CSV database files."""

import os
import csv

def generate_assets():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    resumes_dir = os.path.join(data_dir, "resumes")
    profiles_dir = os.path.join(data_dir, "profiles")

    os.makedirs(resumes_dir, exist_ok=True)
    os.makedirs(profiles_dir, exist_ok=True)

    # 1. Parse resumes and candidates to generate individual text resumes
    candidates = {}
    candidates_csv_path = os.path.join(data_dir, "candidates.csv")
    if os.path.exists(candidates_csv_path):
        with open(candidates_csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                candidates[row["candidate_id"]] = row

    resumes_csv_path = os.path.join(data_dir, "resumes.csv")
    if os.path.exists(resumes_csv_path):
        with open(resumes_csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                cand_id = row["candidate_id"]
                cand_meta = candidates.get(cand_id, {})
                
                name_clean = row["name"].lower().replace(" ", "_")
                filename = f"resume_{name_clean}.txt"
                filepath = os.path.join(resumes_dir, filename)

                content = (
                    f"Candidate Name: {row['name']}\n"
                    f"Candidate ID: {cand_id}\n"
                    f"Applied Job ID: {row['applied_job_id']}\n"
                    f"Target Role: {cand_meta.get('role', 'N/A')}\n"
                    f"Extracted Experience: {row['extracted_experience_years']} years\n"
                    f"Extracted Skills: {row['extracted_skills']}\n\n"
                    f"=== RESUME TEXT SUMMARY ===\n"
                    f"{row['resume_text_snippet']}\n\n"
                    f"=== ADDITIONAL RECRUITER NOTES ===\n"
                    f"{cand_meta.get('notes', 'None')}\n"
                )

                with open(filepath, "w", encoding="utf-8") as out:
                    out.write(content)
                print(f"Generated candidate resume text: {filepath}")

    # 2. Parse benchmarks to generate individual profile benchmark files
    benchmarks_csv_path = os.path.join(data_dir, "benchmarks.csv")
    if os.path.exists(benchmarks_csv_path):
        with open(benchmarks_csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                emp_id = row["employee_id"]
                emp_id_clean = emp_id.lower().replace("-", "_")
                filename = f"profile_{emp_id_clean}.txt"
                filepath = os.path.join(profiles_dir, filename)

                content = (
                    f"Employee ID: {emp_id}\n"
                    f"Current Role: {row['current_role']}\n"
                    f"Matched Job ID: {row['matched_job_id']}\n"
                    f"Years at Company: {row['years_at_company']}\n"
                    f"Total Experience: {row['total_experience_years']} years\n"
                    f"Skills and Competencies: {row['skills']}\n"
                    f"Performance Rating: {row['performance_rating']}\n\n"
                    f"=== BACKGROUND SUMMARY ===\n"
                    f"{row['background_summary']}\n"
                )

                with open(filepath, "w", encoding="utf-8") as out:
                    out.write(content)
                print(f"Generated employee profile benchmark: {filepath}")

if __name__ == "__main__":
    generate_assets()
