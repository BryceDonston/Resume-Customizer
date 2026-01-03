# 📄 Resume Customizer

An AI-powered resume customization tool that uses Claude AI to tailor your resume for specific job postings. Reads job postings directly from your clipboard, automatically extracts job details, customizes your resume, and tracks all your applications.

## ✨ Features

- 🤖 **AI-Powered Customization**: Uses Claude Sonnet 4 to intelligently adapt your resume for each job
- 📋 **Clipboard Integration**: Simply copy the job posting - no more pasting issues or page breaks!
- 📝 **Smart Job Parsing**: Automatically extracts job title, company, requirements, and key skills from messy job postings
- 📊 **Application Tracking**: Maintains a CSV file with all your job applications and details
- 📁 **Organized Storage**: Creates a dedicated folder for each job with resume and job posting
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

**Required packages:**
- `anthropic` - Claude API client
- `python-docx` - Word document generation
- `python-dotenv` - Environment variable management
- `pyperclip` - Clipboard access
- `docx2pdf` - PDF conversion (optional)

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

1. Create a `.env` file in the project root:
   ```bash
   # On Windows
   copy NUL .env
   
   # On Mac/Linux
   touch .env
   ```

2. Open `.env` in a text editor and add your API key:
   ```
   ANTHROPIC_API_KEY=sk-ant-your_actual_api_key_here
   ```

⚠️ **IMPORTANT**: Never commit your `.env` file to GitHub! Add it to `.gitignore`.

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

1. **Copy Job Posting**: Find a job on LinkedIn, Indeed, or any job board. Select and copy the entire job posting (Ctrl+C / Cmd+C).

2. **Run the Script**: The tool will automatically read from your clipboard - no more pasting!

3. **Review Extracted Details**: The tool will show you the extracted job title, company, location, salary, and auto-generated notes about the position.

4. **Add Job Link (Optional)**: Paste the job posting URL if you want to track it.

5. **Customize Notes (Optional)**: The tool auto-generates notes about customer interaction, remote flexibility, schedule type, etc. You can add to or edit these notes.

6. **Wait for Magic**: Claude will customize your resume, and the tool will:
   - Create a dedicated folder for this application
   - Generate customized DOCX and PDF files
   - Save the original job posting
   - Track everything in CSV

7. **Repeat**: Apply to another job or exit.

### Example Session

```
🚀 Welcome to Resume Customizer - Clipboard Mode!
   Powered by Claude API

💡 How it works:
   1. Copy the job posting (Ctrl+C / Cmd+C)
   2. Run this script
   3. We'll read it from your clipboard automatically!
   4. No more paste issues or page breaks! 🎉

============================================================
📋 RESUME CUSTOMIZER - CLIPBOARD MODE
============================================================

📋 Reading job posting from clipboard...

✅ Found 3,247 characters (542 words)
📄 Preview: Resolution Specialist Phoenix, AZ · 6 days ago $20/hr...

Is this the correct job posting? (y/n): y

🔍 Parsing job posting...
✅ Extracted:
   • Job Title: Resolution Specialist
   • Company: Iannarino Fullen Group
   • Location: Phoenix, AZ
   • Salary: $20/hr
   • Job Type: Full-time
   • Notes: customer interaction, hybrid, flexible schedule

🔗 Job link (optional, press Enter to skip): https://linkedin.com/jobs/...

📝 Auto-generated notes: customer interaction, hybrid, flexible schedule
   Add/edit notes (press Enter to keep auto-generated): 

✨ Customizing resume with Claude...
✅ Resume customization complete!

📁 Created folder: Resolution_Specialist_Iannarino_Fullen_Group_20260103
📄 Creating DOCX file...
✅ DOCX created: Resolution_Specialist_Iannarino_Fullen_Group_20260103.docx
📄 Creating PDF file...
✅ PDF created: Resolution_Specialist_Iannarino_Fullen_Group_20260103.pdf
📝 Saving job posting...
✅ Job posting saved: job_posting.txt

🎉 SUCCESS!
   • Job Title: 'Resolution Specialist'
   • Company: 'Iannarino Fullen Group'
   • Added to row 1 of job_tracking.csv
   • Folder created: resumes/Resolution_Specialist_Iannarino_Fullen_Group_20260103/
   • Files saved:
     - Resolution_Specialist_Iannarino_Fullen_Group_20260103.docx
     - Resolution_Specialist_Iannarino_Fullen_Group_20260103.pdf
     - job_posting.txt
   • Job link: https://linkedin.com/jobs/...
   • Notes: customer interaction, hybrid, flexible schedule

🔄 Apply to another job? (y/n):
```

## 📁 Project Structure

```
resume-customizer/
├── customize_resume.py      # Main application
├── base_resume.txt          # Your master resume (you create this)
├── requirements.txt         # Python dependencies
├── .env                     # Your API key (you create this, DO NOT COMMIT)
├── .gitignore              # Keeps sensitive files out of Git
├── README.md               # This file
├── resumes/                # Generated customized resumes
│   ├── JobTitle_Company_20260103/
│   │   ├── JobTitle_Company_20260103.docx
│   │   ├── JobTitle_Company_20260103.pdf
│   │   └── job_posting.txt
│   └── ...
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
| job_type | Full-time/Part-time/Contract/etc |
| job_link | URL to job posting |
| folder_name | Name of the job application folder |
| notes | Auto-generated and custom notes |

**Auto-generated notes include:**
- Customer interaction level (heavy/moderate/light/none)
- Remote flexibility (fully remote/hybrid/on-site)
- Schedule type (flexible/fixed/shifts)
- Whether it could work tandem with another job
- Other notable characteristics

You can open this in Excel, Google Sheets, or any spreadsheet application to track your applications.

## 🛡️ Security Best Practices

1. **Never commit `.env`**: Add it to your `.gitignore` file
2. **Never share your API key**: It's like a password
3. **Use environment variables**: Don't hardcode API keys in your code
4. **Rotate keys regularly**: Generate new API keys periodically
5. **Keep `.env` local**: Never upload it to GitHub, cloud storage, or share it

## 💡 Tips for Best Results

1. **Copy the full job posting**: Include the job description, requirements, and qualifications
2. **Keep your base resume updated**: Regularly update `base_resume.txt` with new experiences
3. **Review the customized resume**: Always check the generated resume before submitting
4. **Use the notes field**: Track important details like interview dates, follow-ups, etc.
5. **Keep job links**: They help you quickly return to the posting later

## 🤝 Contributing to Your Portfolio

This project demonstrates:
- ✅ API integration (Anthropic Claude)
- ✅ Clipboard integration with pyperclip
- ✅ File I/O operations
- ✅ Document generation (DOCX/PDF)
- ✅ Natural Language Processing (job posting parsing)
- ✅ CSV data management
- ✅ Environment variable management
- ✅ Error handling and retry logic
- ✅ Clean code structure with OOP
- ✅ User-friendly CLI interface
- ✅ Organized file system management

## 🐛 Troubleshooting

### "ANTHROPIC_API_KEY not found"
- Make sure you created `.env` file in the project root
- Check that your API key starts with `sk-ant-`
- Make sure there are no spaces around the `=` sign
- Ensure the file is named exactly `.env` (not `.env.txt`)

### "base_resume.txt not found"
- Create `base_resume.txt` in the project root directory
- Add your resume content to the file
- Make sure it's in the same directory as `customize_resume.py`

### "Clipboard is empty"
- Make sure you copied the job posting first (Ctrl+C / Cmd+C)
- Try copying again
- Check that your clipboard manager isn't interfering

### Clipboard error on Linux
If you get clipboard errors on Linux, install one of these:
```bash
# On Ubuntu/Debian
sudo apt-get install xclip

# On Fedora
sudo dnf install xclip
```

### PDF generation fails
- On Windows: Ensure Microsoft Word is installed, or try reinstalling `docx2pdf`
- On Mac/Linux: Install LibreOffice or use the DOCX file directly
- PDF generation is optional - DOCX files work fine for most applications

### API errors
- Check that your API key is valid
- Ensure you have API credits available in your Anthropic account
- Check your internet connection
- Try again in a few moments (may be temporary API issues)

### CSV file locked error
- Close Excel or any program that has `job_tracking.csv` open
- The script will retry and prompt you to close the file

## 📝 Future Enhancements

Potential features to add:
- [ ] GUI interface
- [ ] Cover letter generation
- [ ] Email draft generation
- [ ] Application status tracking
- [ ] Interview preparation notes
- [ ] Salary negotiation suggestions
- [ ] LinkedIn profile optimization
- [ ] Job search analytics dashboard

## 📝 License

This project is open source and available for personal and educational use.

## 🙏 Acknowledgments

- Powered by [Anthropic Claude](https://www.anthropic.com/)
- Built with Python, python-docx, pyperclip, and docx2pdf
- Inspired by the job search struggles we all face

---

Made with ❤️ for job seekers everywhere

**Happy job hunting! 🎯**