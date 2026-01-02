# 📄 Resume Customizer

An AI-powered resume customization tool that uses Claude AI to tailor your resume for specific job postings. Automatically extracts job details, customizes your resume, and tracks all your applications.

## ✨ Features

- 🤖 **AI-Powered Customization**: Uses Claude Sonnet 4 to intelligently adapt your resume for each job
- 📝 **Smart Job Parsing**: Automatically extracts job title, company, requirements, and key skills from messy job postings
- 📊 **Application Tracking**: Maintains a CSV file with all your job applications and details
- 📄 **Multiple Formats**: Generates both DOCX and PDF versions of your customized resume
- 🔒 **Secure**: Keeps your API key safe using environment variables
- 🔄 **Batch Processing**: Apply to multiple jobs in one session
- 💼 **ATS-Friendly**: Generates resumes optimized for Applicant Tracking Systems

## 🚀 Setup

### 1. Clone or Download This Repository

```bash
cd resume-customizer
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note for Windows PDF Generation:**
If you encounter issues with PDF generation, you may need to install Microsoft Word or use an alternative:
```bash
pip install --upgrade docx2pdf
```

### 3. Get Your Anthropic API Key

1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Sign up or log in
3. Navigate to API Keys
4. Create a new API key
5. Copy your API key

### 4. Configure Environment Variables

1. Copy `.env.example` to `.env`:
   ```bash
   copy .env.example .env
   ```

2. Open `.env` in a text editor and add your API key:
   ```
   ANTHROPIC_API_KEY=your_actual_api_key_here
   ```

⚠️ **IMPORTANT**: Never commit your `.env` file to GitHub! It's already in `.gitignore`.

### 5. Create Your Base Resume

Create a file named `base_resume.txt` with your master resume. Format it clearly with sections like:

```
John Doe
Email: john@example.com | Phone: (555) 123-4567
LinkedIn: linkedin.com/in/johndoe

PROFESSIONAL SUMMARY
[Your summary here]

EXPERIENCE
[Your experience here]

EDUCATION
[Your education here]

SKILLS
[Your skills here]
```

## 📖 Usage

### Run the Application

```bash
python customize_resume.py
```

### Workflow

1. **Paste Job Posting**: Copy the entire job posting (from LinkedIn, Indeed, etc.) and paste it into the terminal. Press Enter twice when done.

2. **Review Extracted Details**: The tool will show you the extracted job title, company, location, and salary.

3. **Add Job Link (Optional)**: Paste the job posting URL if you want to track it.

4. **Wait for Magic**: Claude will customize your resume, and the tool will generate DOCX and PDF files.

5. **Check Results**: Your customized resume will be saved in the `resumes/` folder and tracked in `job_tracking.csv`.

6. **Repeat**: Apply to another job or exit.

### Example Session

```
📋 RESUME CUSTOMIZER
============================================================

📝 Paste the job posting below.
   (Press Enter twice when done)

Resolution Specialist
Phoenix, AZ · 6 days ago
$20/hr Hybrid Full-time
...
[paste full job posting]


🔍 Parsing job posting...
✅ Extracted:
   • Job Title: Resolution Specialist
   • Company: Iannarino Fullen Group
   • Location: Phoenix, AZ
   • Salary: $20/hr

🔗 Job link (optional, press Enter to skip): https://linkedin.com/jobs/...

✨ Customizing resume with Claude...
📄 Creating DOCX file...
✅ DOCX created: resumes/Resolution_Specialist_Iannarino_Fullen_Group_20260101.docx
📄 Creating PDF file...
✅ PDF created: resumes/Resolution_Specialist_Iannarino_Fullen_Group_20260101.pdf

🎉 SUCCESS!
   • Job Title: 'Resolution Specialist'
   • Company: 'Iannarino Fullen Group'
   • Added to row 1 of job_tracking.csv
   • Resume saved as: Resolution_Specialist_Iannarino_Fullen_Group_20260101.docx
   • Job link: https://linkedin.com/jobs/...

🔄 Apply to another job? (y/n):
```

## 📁 Project Structure

```
resume-customizer/
├── customize_resume.py      # Main application
├── base_resume.txt          # Your master resume (you create this)
├── requirements.txt         # Python dependencies
├── .env                     # Your API key (you create this, DO NOT COMMIT)
├── .env.example            # Template for .env
├── .gitignore              # Keeps sensitive files out of Git
├── README.md               # This file
├── resumes/                # Generated customized resumes
│   └── .gitkeep
└── job_tracking.csv        # Application tracking spreadsheet
```

## 📊 Job Tracking CSV

The `job_tracking.csv` file contains:

| Column | Description |
|--------|-------------|
| timestamp | When you applied |
| job_title | Position title |
| company_name | Company name |
| location | Job location |
| salary | Salary/pay rate |
| job_type | Full-time/Part-time/etc |
| job_link | URL to job posting |
| folder_name | Name of the job application folder |
| notes | Additional notes |

You can open this in Excel, Google Sheets, or any spreadsheet application.

## 🛡️ Security Best Practices

1. **Never commit `.env`**: Your `.gitignore` already excludes it
2. **Never share your API key**: It's like a password
3. **Use environment variables**: Don't hardcode API keys in your code
4. **Rotate keys regularly**: Generate new API keys periodically

## 🤝 Contributing to Your Portfolio

This project demonstrates:
- ✅ API integration (Anthropic Claude)
- ✅ File I/O operations
- ✅ Document generation (DOCX/PDF)
- ✅ Data parsing and extraction
- ✅ CSV data management
- ✅ Environment variable management
- ✅ Error handling
- ✅ Clean code structure
- ✅ User-friendly CLI interface

## 🐛 Troubleshooting

### "ANTHROPIC_API_KEY not found"
- Make sure you created `.env` file (not `.env.example`)
- Check that your API key is set correctly in `.env`
- Make sure there are no spaces around the `=` sign

### "base_resume.txt not found"
- Create `base_resume.txt` in the project root directory
- Add your resume content to the file

### PDF generation fails
- On Windows: Ensure Microsoft Word is installed, or try reinstalling `docx2pdf`
- On Mac/Linux: Install LibreOffice or use the DOCX file directly

### API errors
- Check that your API key is valid
- Ensure you have API credits available
- Check your internet connection

## 📝 License

This project is open source and available for personal and educational use.

## 🙏 Acknowledgments

- Powered by [Anthropic Claude](https://www.anthropic.com/)
- Built with Python, python-docx, and docx2pdf

---

Made with ❤️ for job seekers everywhere