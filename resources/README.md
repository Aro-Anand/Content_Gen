# Educational Resources

This directory contains all educational PDF resources organized by grade levels.

## 📁 Directory Structure

```
resources/
├── pdfs/
│   ├── grade_1/    # Grade 1 materials
│   ├── grade_2/    # Grade 2 materials
│   ├── grade_3/    # Grade 3 materials
│   ├── grade_4/    # Grade 4 materials
│   ├── grade_5/    # Grade 5 materials
│   ├── grade_6/    # Grade 6 materials
│   ├── grade_7/    # Grade 7 materials
│   ├── grade_8/    # Grade 8 materials
│   ├── grade_9/    # Grade 9 materials
│   ├── grade_10/   # Grade 10 materials
│   ├── grade_11/   # Grade 11 materials
│   └── grade_12/   # Grade 12 materials
└── README.md       # This file
```

## 📚 How to Add Resources

### Method 1: Using the Web Interface (Recommended)

1. Start the application: `python main.py`
2. Navigate to "Upload Resources" page
3. Select your PDF files
4. Choose the appropriate:
   - Grade/Class level
   - Subject
   - Content type (Syllabus, Material, Notes, Exercises, Examples)
   - Topic (optional)
5. Click "Upload Files"

### Method 2: Manual Upload

1. Place PDF files in the appropriate grade folder
2. Use the CLI to process them:
   ```bash
   python -c "
   import asyncio
   from database.vector_store import vector_store
   from pathlib import Path
   
   async def add_manual():
       await vector_store.initialize()
       await vector_store.add_pdf_document(
           Path('resources/pdfs/grade_10/math_quadratic.pdf'),
           'grade_10',
           'Mathematics',
           'Material',
           'Quadratic Equations'
       )
   
   asyncio.run(add_manual())
   "
   ```

## 📋 Supported Content Types

- **Syllabus**: Course outlines and curriculum documents
- **Material**: Teaching materials and textbook content
- **Notes**: Study notes and summaries
- **Exercises**: Practice problems and worksheets
- **Examples**: Worked examples and case studies

## 🎯 Supported Subjects

- Mathematics
- Science
- English
- History
- Geography
- Physics
- Chemistry
- Biology
- Computer Science
- Economics

## 📝 File Naming Conventions

For better organization, consider using these naming patterns:

```
[Subject]_[Topic]_[ContentType]_[Grade].pdf

Examples:
- Mathematics_Algebra_Material_Grade10.pdf
- Science_Physics_Exercises_Grade11.pdf
- English_Grammar_Notes_Grade8.pdf
```

## 🔍 Content Processing

When you upload PDFs:

1. **Text Extraction**: PDF content is extracted using PyPDF2
2. **Chunking**: Content is split into manageable chunks
3. **Embedding**: Text chunks are converted to vector embeddings
4. **Indexing**: Embeddings are stored in FAISS index
5. **Metadata**: Grade, subject, topic information is preserved

## 📊 Database Integration

All uploaded resources are automatically:
- Indexed in the FAISS vector database
- Made searchable by content similarity
- Filtered by grade and subject
- Used to enhance content generation

## 🚀 Best Practices

1. **Quality**: Upload high-quality, text-based PDFs
2. **Organization**: Use consistent naming and categorization
3. **Coverage**: Include diverse content types for each subject
4. **Updates**: Regularly update with new materials
5. **Validation**: Review generated content to ensure quality

## 🔧 Troubleshooting

### Common Issues

1. **PDF Not Processing**: Ensure PDF contains extractable text
2. **Upload Fails**: Check file size and format
3. **Search Not Working**: Verify content was properly indexed

### Solutions

- Use text-based PDFs (not scanned images)
- Keep file sizes reasonable (< 50MB)
- Check console output for error messages
- Restart the system if indexing fails

## 📈 Monitoring

You can monitor your resource database through:

1. **Web Interface**: "Database Status" page shows statistics
2. **CLI**: Use database utilities to check content
3. **Logs**: Console output shows processing status

---

**Start by uploading some sample PDFs to see the system in action! 📚✨**
