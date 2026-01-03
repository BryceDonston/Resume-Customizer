import os
import csv
import re
from datetime import datetime
from pathlib import Path
from anthropic import Anthropic
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from dotenv import load_dotenv
import pyperclip

# Load environment variables
load_dotenv()
BASE_DIR = Path(__file__).resolve().parent

class ResumeCustomizer:
    def __init__(self):
        self.api_key = os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in .env file")
        
        # Validate API key format
        if not self.api_key.startswith('sk-ant-'):
            raise ValueError(f"Invalid API key format. Key should start with 'sk-ant-' but got: {self.api_key[:10]}...")
        
        self.client = Anthropic(api_key=self.api_key)
        self.base_resume_path = BASE_DIR / "base_resume.txt"
        self.resumes_dir = BASE_DIR / "resumes"
        self.csv_path = BASE_DIR / "job_tracking.csv"
        
        # Ensure directories and files exist
        self.resumes_dir.mkdir(exist_ok=True)
        self._initialize_csv()
    
    def _initialize_csv(self):
        """Initialize CSV file with headers if it doesn't exist or is corrupted"""
        # Check if CSV exists and has proper headers
        needs_init = False
        
        if not self.csv_path.exists():
            needs_init = True
        else:
            # Check if headers exist
            try:
                with open(self.csv_path, 'r', encoding='utf-8') as f:
                    first_line = f.readline().strip()
                    if not first_line.startswith('timestamp'):
                        print("⚠️  CSV headers corrupted, reinitializing...")
                        needs_init = True
            except:
                needs_init = True
        
        if needs_init:
            with open(self.csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'timestamp', 'job_title', 'company_name', 'location', 
                    'salary', 'job_type', 'job_link', 'folder_name', 'notes'
                ])
            print(f"✅ Initialized CSV tracking file: {self.csv_path}")
    
    def get_job_posting_from_clipboard(self):
        """Read job posting directly from clipboard"""
        print("\n📋 Reading job posting from clipboard...")
        
        try:
            posting_text = pyperclip.paste()
            
            if not posting_text.strip():
                print("❌ Clipboard is empty!")
                print("   Please copy the job posting first (Ctrl+C / Cmd+C)")
                return None
            
            # Show preview
            char_count = len(posting_text)
            word_count = len(posting_text.split())
            preview = posting_text[:200].replace('\n', ' ')
            
            print(f"\n✅ Found {char_count} characters ({word_count} words)")
            print(f"📄 Preview: {preview}...")
            
            # Confirm with user
            confirm = input("\nIs this the correct job posting? (y/n): ").strip().lower()
            
            if confirm == 'y':
                return posting_text
            else:
                print("\n⚠️  Please copy the correct job posting and try again.")
                return None
                
        except Exception as e:
            print(f"\n❌ Clipboard error: {e}")
            print("\n💡 Make sure you have pyperclip installed:")
            print("   pip install pyperclip")
            return None
    
    def parse_job_posting(self, posting_text):
        """Extract job details from messy job posting text using Claude"""
        print("\n🔍 Parsing job posting...")
        
        prompt = f"""Analyze this job posting and extract the following information in a structured format.

This is a messy job posting copied from LinkedIn. Extract the core information.

Job Posting:
{posting_text[:3000]}

Please extract and return ONLY a JSON object with these fields (use "N/A" if not found):
{{
    "job_title": "the job title (just the core title, not the full heading)",
    "company_name": "the company name",
    "location": "location (city, state)",
    "salary": "salary or pay rate",
    "job_type": "Full-time/Part-time/Contract/etc",
    "key_requirements": ["list", "of", "key", "requirements"],
    "key_skills": ["list", "of", "required", "skills"],
    "notes": "Brief comma-separated notes about: customer interaction (heavy/moderate/light/none), remote flexibility (fully remote/hybrid/on-site), schedule (flexible/fixed/shifts), could work tandem with another job (yes/no/maybe), other notable characteristics"
}}

Return ONLY the JSON, no other text."""

        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response_text = message.content[0].text
            # Extract JSON from response (in case Claude adds any wrapper text)
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                import json
                job_details = json.loads(json_match.group())
                return job_details
            else:
                raise ValueError("Could not parse JSON from response")
                
        except Exception as e:
            print(f"⚠️  Error parsing job posting: {e}")
            print("⚠️  Using manual extraction...")
            return self._manual_fallback_parse(posting_text)
    
    def _manual_fallback_parse(self, posting_text):
        """Fallback parser if Claude fails - extracts from LinkedIn format"""
        print("📝 Manually extracting job details from text...")
        
        lines = [line.strip() for line in posting_text.strip().split('\n') if line.strip()]
        
        # Try to extract job title and company from first few lines
        job_title = "Unknown Position"
        company_name = "Unknown Company"
        location = "N/A"
        salary = "N/A"
        job_type = "N/A"
        notes = ""
        
        # LinkedIn format usually has title in first line, look for company with "at"
        if lines:
            # First line often has the title
            first_line = lines[0]
            # Remove common LinkedIn metadata
            first_line = re.sub(r'\d+\s+(days?|hours?|weeks?)\s+ago.*', '', first_line)
            first_line = re.sub(r'\d+\s+applicants.*', '', first_line)
            first_line = re.sub(r'(Remote|Hybrid|On-site).*', '', first_line)
            job_title = first_line.strip()[:100]  # Limit to 100 chars
            
            # Look for company name (often has "at" before it)
            for line in lines[:10]:
                if ' at ' in line.lower():
                    parts = line.split(' at ')
                    if len(parts) > 1:
                        company_name = parts[-1].strip()
                        company_name = re.sub(r'(Show more|Apply|Save).*', '', company_name)
                        company_name = company_name[:100]
                        break
                elif 'company' in line.lower() or 'technologies' in line.lower():
                    company_name = line.strip()[:100]
                    break
            
            # Look for location
            for line in lines[:10]:
                if re.search(r'\b[A-Z][a-z]+,\s*[A-Z]{2}\b', line):
                    match = re.search(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s*[A-Z]{2})\b', line)
                    if match:
                        location = match.group(1)
                        break
            
            # Look for salary
            for line in lines[:20]:
                if '$' in line and ('hr' in line.lower() or 'hour' in line.lower() or 'year' in line.lower() or 'k' in line.lower()):
                    salary_match = re.search(r'\$[\d,]+(k|/hr|/hour|/year)?', line, re.IGNORECASE)
                    if salary_match:
                        salary = salary_match.group(0)
                        break
            
            # Look for job type
            for line in lines[:10]:
                if 'full-time' in line.lower():
                    job_type = 'Full-time'
                    break
                elif 'part-time' in line.lower():
                    job_type = 'Part-time'
                    break
                elif 'contract' in line.lower():
                    job_type = 'Contract'
                    break
            
            # Generate basic notes from manual parsing
            notes_parts = []
            posting_lower = posting_text.lower()
            
            # Check for remote work
            if 'remote' in posting_lower and 'hybrid' not in posting_lower:
                notes_parts.append("fully remote")
            elif 'hybrid' in posting_lower:
                notes_parts.append("hybrid")
            elif 'on-site' in posting_lower or 'onsite' in posting_lower:
                notes_parts.append("on-site")
            
            # Check for customer interaction
            if any(word in posting_lower for word in ['customer service', 'customer support', 'client calls', 'customer calls']):
                notes_parts.append("customer interaction")
            
            # Check for schedule flexibility
            if 'flexible' in posting_lower or 'flex' in posting_lower:
                notes_parts.append("flexible schedule")
            
            notes = ", ".join(notes_parts) if notes_parts else "N/A"
        
        return {
            "job_title": job_title,
            "company_name": company_name,
            "location": location,
            "salary": salary,
            "job_type": job_type,
            "key_requirements": [],
            "key_skills": [],
            "notes": notes
        }
    
    def customize_resume(self, base_resume, job_details):
        """Use Claude to customize resume for specific job"""
        print("\n✨ Customizing resume with Claude...")
        
        requirements = "\n".join(f"- {req}" for req in job_details.get('key_requirements', []))
        skills = ", ".join(job_details.get('key_skills', []))
        
        prompt = f"""You are an expert resume writer. Customize this resume for the following job posting.

JOB DETAILS:
- Title: {job_details['job_title']}
- Company: {job_details['company_name']}
- Location: {job_details['location']}

KEY REQUIREMENTS:
{requirements}

KEY SKILLS NEEDED: {skills}

ORIGINAL RESUME:
{base_resume}

INSTRUCTIONS:
1. Rewrite the professional summary to align with this specific role
2. Reorder and rewrite bullet points to emphasize relevant experience
3. Naturally incorporate keywords from the job requirements
4. Highlight transferable skills for any requirements not directly met
5. Keep the resume to 1-2 pages maximum
6. Maintain ATS-friendly formatting (no tables, simple structure)
7. Use strong action verbs and quantify achievements where possible

Return ONLY the customized resume text, properly formatted with clear sections. Do not include any preamble or explanation."""

        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            customized_resume = message.content[0].text.strip()
            print("✅ Resume customization complete!")
            return customized_resume
            
        except Exception as e:
            print(f"❌ Error customizing resume: {e}")
            print("⚠️  Returning original resume without customization")
            return base_resume  # Return original if customization fails
    
    def create_docx(self, resume_text, filepath):
        """Create a formatted DOCX file"""
        print("\n📄 Creating DOCX file...")
        
        doc = Document()
        
        # Set margins
        sections = doc.sections
        for section in sections:
            section.top_margin = Inches(0.5)
            section.bottom_margin = Inches(0.5)
            section.left_margin = Inches(0.7)
            section.right_margin = Inches(0.7)
        
        # Parse and format the resume
        lines = resume_text.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if it's a section header (all caps or ends with colon)
            if line.isupper() or line.endswith(':'):
                # Section header
                p = doc.add_paragraph(line)
                p.style = 'Heading 2'
                run = p.runs[0]
                run.font.size = Pt(12)
                run.bold = True
            elif line.startswith('•') or line.startswith('-') or line.startswith('*'):
                # Bullet point
                p = doc.add_paragraph(line.lstrip('•-*').strip(), style='List Bullet')
                run = p.runs[0]
                run.font.size = Pt(11)
            else:
                # Regular text
                p = doc.add_paragraph(line)
                run = p.runs[0]
                run.font.size = Pt(11)
        
        # Save document
        doc.save(filepath)
        return filepath
    
    def create_pdf(self, docx_path):
        """Convert DOCX to PDF"""
        print("📄 Creating PDF file...")
        try:
            from docx2pdf import convert
            pdf_path = docx_path.with_suffix('.pdf')
            convert(str(docx_path), str(pdf_path))
            return pdf_path
        except ImportError:
            print("⚠️  docx2pdf not installed. Install it with: pip install docx2pdf")
            print("⚠️  PDF generation skipped. DOCX file created successfully.")
            return None
        except Exception as e:
            print(f"⚠️  Could not create PDF: {e}")
            print("⚠️  DOCX file created successfully.")
            return None
    
    def save_job_posting(self, posting_text, filepath):
        """Save the original job posting as a text file"""
        print("📝 Saving job posting...")
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(posting_text)
        return filepath
    
    def add_to_tracking(self, job_details, folder_name, job_link="N/A", notes=""):
        """Add job application to CSV tracking"""
        # Use notes from job_details if no custom notes provided
        if not notes:
            notes = job_details.get('notes', 'N/A')
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                with open(self.csv_path, 'a', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    row = [
                        datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        job_details.get('job_title', 'N/A'),
                        job_details.get('company_name', 'N/A'),
                        job_details.get('location', 'N/A'),
                        job_details.get('salary', 'N/A'),
                        job_details.get('job_type', 'N/A'),
                        job_link,
                        folder_name,  # Store folder name instead of just filename
                        notes
                    ]
                    writer.writerow(row)
                
                # Get row number
                with open(self.csv_path, 'r', encoding='utf-8') as f:
                    row_count = sum(1 for _ in f)
                
                return row_count - 1  # Subtract header row
                
            except PermissionError:
                if attempt < max_retries - 1:
                    print(f"\n⚠️  CSV file is open in another program (Excel?)")
                    print(f"   Please close it and press Enter to retry (attempt {attempt + 1}/{max_retries})...")
                    input()
                else:
                    print(f"\n❌ Could not save to CSV after {max_retries} attempts.")
                    print(f"   Your resume was still created successfully!")
                    print(f"   Close Excel and manually add this row to {self.csv_path.name}:")
                    print(f"   {datetime.now().strftime('%Y-%m-%d %H:%M:%S')},{job_details.get('job_title', 'N/A')},{job_details.get('company_name', 'N/A')},...")
                    return -1  # Indicate tracking failed but don't crash
            except Exception as e:
                print(f"\n❌ Unexpected error saving to CSV: {e}")
                return -1
    
    def generate_folder_name(self, job_details):
        """Generate a clean folder name for this job application"""
        job_title = job_details.get('job_title', 'Position')
        company = job_details.get('company_name', 'Company')
        
        # Clean strings for folder name - be more aggressive
        # Remove common LinkedIn artifacts
        job_title = re.sub(r'\(.*?\)', '', job_title)  # Remove parentheses
        job_title = re.sub(r'\d+\s+(days?|hours?|weeks?)\s+ago', '', job_title)
        job_title = re.sub(r'\d+\s+applicants?', '', job_title)
        
        # Clean non-alphanumeric
        job_title_clean = re.sub(r'[^\w\s-]', '', job_title).strip()
        job_title_clean = re.sub(r'[-\s]+', '_', job_title_clean)
        job_title_clean = job_title_clean[:50]  # Limit to 50 chars
        
        company_clean = re.sub(r'[^\w\s-]', '', company).strip()
        company_clean = re.sub(r'[-\s]+', '_', company_clean)
        company_clean = company_clean[:30]  # Limit to 30 chars
        
        date_str = datetime.now().strftime('%Y%m%d')
        
        folder_name = f"{job_title_clean}_{company_clean}_{date_str}"
        return folder_name
    
    def process_job(self):
        """Main workflow for processing a single job"""
        print("\n" + "="*60)
        print("📋 RESUME CUSTOMIZER - CLIPBOARD MODE")
        print("="*60)
        
        # Get job posting from clipboard
        posting_text = self.get_job_posting_from_clipboard()
        
        if not posting_text:
            return False
        
        # Parse job details
        job_details = self.parse_job_posting(posting_text)
        
        print(f"\n✅ Extracted:")
        print(f"   • Job Title: {job_details.get('job_title', 'N/A')}")
        print(f"   • Company: {job_details.get('company_name', 'N/A')}")
        print(f"   • Location: {job_details.get('location', 'N/A')}")
        print(f"   • Salary: {job_details.get('salary', 'N/A')}")
        print(f"   • Job Type: {job_details.get('job_type', 'N/A')}")
        
        # Display auto-generated notes
        auto_notes = job_details.get('notes', 'N/A')
        if auto_notes and auto_notes != 'N/A':
            print(f"   • Notes: {auto_notes}")
        
        # Get optional job link
        job_link = input("\n🔗 Job link (optional, press Enter to skip): ").strip()
        
        # Allow user to add/edit notes
        print(f"\n📝 Auto-generated notes: {auto_notes}")
        custom_notes = input("   Add/edit notes (press Enter to keep auto-generated): ").strip()
        final_notes = custom_notes if custom_notes else auto_notes
        
        # Read base resume
        if not self.base_resume_path.exists():
            print(f"\n❌ Error: {self.base_resume_path} not found!")
            print("   Please create base_resume.txt with your resume content.")
            return False
        
        with open(self.base_resume_path, 'r', encoding='utf-8') as f:
            base_resume = f.read()
        
        # Customize resume
        customized_resume = self.customize_resume(base_resume, job_details)
        
        # Generate folder name
        folder_name = self.generate_folder_name(job_details)
        job_folder = self.resumes_dir / folder_name
        
        # Create the job folder
        job_folder.mkdir(exist_ok=True)
        print(f"\n📁 Created folder: {folder_name}")
        
        # Create file paths
        base_filename = folder_name  # Use same name for all files
        docx_path = job_folder / f"{base_filename}.docx"
        txt_path = job_folder / "job_posting.txt"
        
        # Save job posting text
        self.save_job_posting(posting_text, txt_path)
        print(f"✅ Job posting saved: {txt_path.name}")
        
        # Create DOCX
        self.create_docx(customized_resume, docx_path)
        print(f"✅ DOCX created: {docx_path.name}")
        
        # Create PDF
        pdf_path = self.create_pdf(docx_path)
        if pdf_path:
            print(f"✅ PDF created: {pdf_path.name}")
        
        # Add to tracking with final notes
        row_num = self.add_to_tracking(job_details, folder_name, job_link, final_notes)
        
        print(f"\n🎉 SUCCESS!")
        print(f"   • Job Title: '{job_details.get('job_title', 'N/A')}'")
        print(f"   • Company: '{job_details.get('company_name', 'N/A')}'")
        
        if row_num > 0:
            print(f"   • Added to row {row_num} of {self.csv_path.name}")
        elif row_num == -1:
            print(f"   ⚠️  CSV tracking skipped (file was locked)")
        
        print(f"   • Folder created: resumes/{folder_name}/")
        print(f"   • Files saved:")
        print(f"     - {base_filename}.docx")
        if pdf_path:
            print(f"     - {base_filename}.pdf")
        print(f"     - job_posting.txt")
        
        if job_link and job_link.lower() != 'n/a':
            print(f"   • Job link: {job_link}")
        else:
            print(f"   • Job link: Not provided")
        
        if final_notes and final_notes != 'N/A':
            print(f"   • Notes: {final_notes}")
        
        return True
    
    def run(self):
        """Main application loop"""
        print("\n🚀 Welcome to Resume Customizer - Clipboard Mode!")
        print("   Powered by Claude API")
        print("\n💡 How it works:")
        print("   1. Copy the job posting (Ctrl+C / Cmd+C)")
        print("   2. Run this script")
        print("   3. We'll read it from your clipboard automatically!")
        print("   4. No more paste issues or page breaks! 🎉\n")
        
        while True:
            try:
                success = self.process_job()
                
                if success:
                    continue_prompt = input("\n🔄 Apply to another job? (y/n): ").strip().lower()
                    if continue_prompt == 'y':
                        print("\n💡 Copy the next job posting to your clipboard and press Enter...")
                        input()
                    else:
                        break
                else:
                    retry = input("\n🔄 Try again? (y/n): ").strip().lower()
                    if retry == 'y':
                        print("\n💡 Copy the job posting to your clipboard and press Enter...")
                        input()
                    else:
                        break
                        
            except KeyboardInterrupt:
                print("\n\n👋 Exiting...")
                break
            except Exception as e:
                print(f"\n❌ Unexpected error: {e}")
                retry = input("\n🔄 Try again? (y/n): ").strip().lower()
                if retry != 'y':
                    break
        
        print("\n✨ Thanks for using Resume Customizer!")
        print(f"   Check your applications in: {self.csv_path}")
        print(f"   Find your resumes in: {self.resumes_dir}/\n")

if __name__ == "__main__":
    try:
        customizer = ResumeCustomizer()
        customizer.run()
    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
        print("\n🔧 Please check your .env file:")
        print("   1. Make sure it exists (copy .env.example to .env)")
        print("   2. Add your API key: ANTHROPIC_API_KEY=sk-ant-...")
        print("   3. Get your key from: https://console.anthropic.com/\n")
    except Exception as e:
        print(f"\n❌ Fatal Error: {e}\n")