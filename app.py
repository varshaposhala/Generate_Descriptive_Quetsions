import streamlit as st
from openai import OpenAI
import pandas as pd
import re

st.set_page_config(page_title="Question Generator", layout="wide")

st.title("📚 AI Question & Answer Generator")
st.markdown("Generate questions and answers based on marks, topics, and Bloom's Taxonomy levels")

# Initialize session state for storing questions
if 'questions_data' not in st.session_state:
    st.session_state.questions_data = None
if 'current_bloom_level' not in st.session_state:
    st.session_state.current_bloom_level = None

# Default examples for different Bloom's levels
DEFAULT_EXAMPLES = {
    "Remember": """Q1. What does the floor division operator // do in Python? (2 marks)
Answer: The floor division operator // in Python performs division and returns the largest integer less than or equal to the result. It rounds down to the nearest whole number, discarding any decimal portion.""",
    
    "Understand": """Q1. What is indentation in Python and why is it important? (3 marks)
Answer: Indentation in Python refers to the spaces or tabs at the beginning of a code line. It is crucial because Python uses indentation to define code blocks and scope, unlike other languages that use braces or keywords. Incorrect indentation leads to IndentationError and affects program logic.""",
    
    "Apply": """Q1. How do you calculate the square root of a number in Python? (4 marks)
Answer: To calculate the square root in Python, you can use the math.sqrt() function. First, import the math module using 'import math', then call math.sqrt(number). For example: 
import math
result = math.sqrt(16)  # Returns 4.0
Alternatively, you can use the exponent operator: number ** 0.5"""
}

# Sidebar for API Key
with st.sidebar:
    st.header("⚙️ Configuration")
    api_key = st.text_input("OpenAI API Key", type="password", help="Enter your OpenAI API key")
    st.markdown("---")
    st.markdown("### Bloom's Taxonomy Levels")
    st.markdown("""
    - **Remember**: Frame questions that require students to recall concepts taught in class.
    - **Understand**: Frame questions that assess students' comprehension of the concepts covered in class.
    - **Apply**: Frame questions where students need to use the knowledge acquired in class to solve problems or scenarios.
    - **Analyze**: Frame questions that encourage students to identify and interpret new ideas or relationships introduced in the course.
    - **Evaluate**: Frame questions that require students to make decisions based on the knowledge and concepts learned in class.
    - **Create**: Frame questions that challenge students to develop new ideas, solutions, or concepts using the material taught in the syllabus.
    """)

# Main input section
col1, col2 = st.columns(2)

with col1:
    marks = st.number_input("Total Marks", min_value=1, max_value=100, value=10, step=1)
    
    topics = st.text_area(
        "Topics (one per line or comma-separated)",
        height=100,
        placeholder="e.g., Data Structures, Algorithms, Database Management"
    )

with col2:
    bloom_level = st.selectbox(
        "Bloom's Taxonomy Level",
        ["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"]
    )
    
    num_questions = st.number_input("Number of Questions", min_value=1, max_value=20, value=5, step=1)

# Syllabus content section
st.markdown("---")
st.subheader("📖 Syllabus Content (Optional)")
syllabus_content = st.text_area(
    "Provide detailed syllabus content (if provided, questions will be generated from this instead of topics)",
    height=150,
    placeholder="Paste your syllabus content here. If provided, this will be used instead of the topics field above.",
    help="If you provide syllabus content, it will take priority over the topics field"
)

# Additional comments section
st.subheader("💬 Additional Comments/Guidelines (Optional)")
additional_comments = st.text_area(
    "Add any specific guidelines, instructions, or preferences for question generation",
    height=100,
    placeholder="e.g., Focus on practical applications, Include diagrams descriptions, Avoid theoretical questions, etc.",
    help="These comments will be added to the prompt as additional guidelines"
)

# Example format section
st.markdown("---")
st.subheader("📝 Question & Answer Format Example")

default_example = DEFAULT_EXAMPLES.get(bloom_level, DEFAULT_EXAMPLES["Remember"])

example_format = st.text_area(
    "Provide an example of how questions and answers should be formatted",
    value=default_example,
    height=150,
    help="Default example provided based on selected Bloom's level. You can modify it as needed."
)

def parse_questions_to_dataframe(content, bloom_level):
    """Parse generated content into a structured dataframe"""
    lines = content.strip().split('\n')
    questions = []
    current_question = None
    current_answer = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Check if line starts with Q followed by number
        q_match = re.match(r'^Q(\d+)\.\s*(.+?)(?:\s*\((\d+)\s*marks?\))?$', line, re.IGNORECASE)
        if q_match:
            # Save previous question if exists
            if current_question:
                questions.append({
                    'Question': current_question['text'],
                    'Answer': '\n'.join(current_answer).strip(),
                    "Bloom's Taxonomy Level": bloom_level
                })
            
            # Start new question
            q_text = q_match.group(2).strip()
            q_marks = q_match.group(3) if q_match.group(3) else str(marks)
            
            # Include marks in question text if present
            if q_marks:
                q_text = f"{q_text} ({q_marks} marks)"
            
            current_question = {'text': q_text}
            current_answer = []
        elif line.lower().startswith('answer:'):
            current_answer.append(line[7:].strip())
        elif current_question:
            current_answer.append(line)
    
    # Add the last question
    if current_question:
        questions.append({
            'Question': current_question['text'],
            'Answer': '\n'.join(current_answer).strip(),
            "Bloom's Taxonomy Level": bloom_level
        })
    
    return pd.DataFrame(questions)

def dataframe_to_text(df):
    """Convert dataframe to tab-separated format for direct spreadsheet paste"""
    text_parts = []
    text_parts.append("Question\tAnswer\tBloom's Taxonomy Level")
    
    for idx, row in df.iterrows():
        bloom_level = row["Bloom's Taxonomy Level"]
        # Replace newlines in answers with spaces for single-cell paste
        question = row['Question'].replace('\n', ' ').replace('\t', ' ')
        answer = row['Answer'].replace('\n', ' ').replace('\t', ' ')
        text_parts.append(f"{question}\t{answer}\t{bloom_level}")
    
    return '\n'.join(text_parts)

# Generate button
if st.button("🚀 Generate Questions & Answers", type="primary", use_container_width=True):
    if not api_key:
        st.error("⚠️ Please enter your OpenAI API key in the sidebar!")
    elif not topics.strip() and not syllabus_content.strip():
        st.error("⚠️ Please enter either topics or syllabus content!")
    else:
        try:
            client = OpenAI(api_key=api_key)
            
            topics_list = [t.strip() for t in topics.replace('\n', ',').split(',') if t.strip()]
            topics_str = ", ".join(topics_list)
            
            if syllabus_content.strip():
                content_source = f"Syllabus Content:\n{syllabus_content.strip()}"
                content_instruction = f"Generate questions strictly from the provided syllabus content"
            else:
                content_source = f"Topics: {topics_str}"
                content_instruction = f"Generate questions from the following topics: {topics_str}"
            
            half_questions = num_questions // 2
            remaining_questions = num_questions - half_questions
            
            distribution_instruction = ""
            if syllabus_content.strip():
                distribution_instruction = f"\n9. IMPORTANT - Question Distribution: Generate {half_questions} questions from the TOP/BEGINNING portion of the syllabus content and {remaining_questions} questions from the BOTTOM/END portion of the syllabus content. Ensure balanced coverage of the entire syllabus."
            
            bloom_definitions = {
                "Remember": "Frame questions that require students to recall concepts taught in class.",
                "Understand": "Frame questions that assess students' comprehension of the concepts covered in class.",
                "Apply": "Frame questions where students need to use the knowledge acquired in class to solve problems or scenarios.",
                "Analyze": "Frame questions that encourage students to identify and interpret new ideas or relationships introduced in the course.",
                "Evaluate": "Frame questions that require students to make decisions based on the knowledge and concepts learned in class.",
                "Create": "Frame questions that challenge students to develop new ideas, solutions, or concepts using the material taught in the syllabus."
            }
            
            bloom_definition = bloom_definitions.get(bloom_level, "")
            
            prompt = f"""Generate {num_questions} questions and answers based on the following criteria:

- Total Marks per Question: {marks}
- Number of Questions: {num_questions}
- Bloom's Taxonomy Level: {bloom_level}
- Bloom's Level Definition: {bloom_definition}

{content_source}

Requirements:
1. Generate exactly {num_questions} questions, each worth {marks} marks
2. Focus on the {bloom_level} level of Bloom's Taxonomy
3. {content_instruction}
4. Each question should clearly indicate its mark value
5. Provide detailed, comprehensive answers appropriate for {marks} marks
6. Answers should match the depth and detail level shown in the example format
7. Generate unique, diverse questions that avoid repetition
8. Ensure answers are thorough and appropriate for the {bloom_level} cognitive level{distribution_instruction}
9. No open ended Questions
10. Generate the questions and answers within the specified syllabus only.

{f'Additional Guidelines:{chr(10)}{additional_comments}' if additional_comments.strip() else ''}

Follow this format for questions and answers:
{example_format}

Format each question as:
Q[number]. [Question text] ({marks} marks)
Answer: [Detailed answer appropriate for {marks} marks]

Generate diverse and unique questions each time. Strictly follow all requirements above."""

            with st.spinner("🤖 Generating questions and answers..."):
                response = client.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {"role": "system", "content": f"You are an expert educator who creates high-quality exam questions and model answers based on Bloom's Taxonomy levels. You specialize in creating questions at the {bloom_level} level."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=3000
                )
                
                generated_content = response.choices[0].message.content
                st.session_state.questions_data = parse_questions_to_dataframe(generated_content, bloom_level)
                st.session_state.current_bloom_level = bloom_level
                st.success("✅ Questions and Answers Generated Successfully!")
                
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            st.info("Please check your API key and try again.")

# Display results if available
if st.session_state.questions_data is not None and not st.session_state.questions_data.empty:
    st.markdown("---")
    st.markdown("### 📋 Generated Questions & Answers")
    
    # Create a copy for display with row numbers and delete buttons
    display_df = st.session_state.questions_data.copy()
    
    # Display the dataframe with checkboxes for deletion
    st.markdown("**Select rows to delete:**")
    
    # Create columns for the table header
    col_check, col_q, col_a, col_b = st.columns([0.5, 3, 4, 1.5])
    with col_check:
        st.markdown("**Delete**")
    with col_q:
        st.markdown("**Question**")
    with col_a:
        st.markdown("**Answer**")
    with col_b:
        st.markdown("**Bloom's Level**")
    
    st.markdown("---")
    
    # Track which rows to delete
    rows_to_delete = []
    
    # Display each row with a checkbox
    for idx, row in display_df.iterrows():
        col_check, col_q, col_a, col_b = st.columns([0.5, 3, 4, 1.5])
        
        with col_check:
            if st.checkbox("", key=f"check_{idx}", label_visibility="collapsed"):
                rows_to_delete.append(idx)
        
        with col_q:
            st.markdown(f"{row['Question']}")
        
        with col_a:
            st.markdown(f"{row['Answer']}")
        
        with col_b:
            bloom_level = row["Bloom's Taxonomy Level"]
            st.markdown(f"{bloom_level}")
        
        st.markdown("---")
    
    # Delete selected rows button
    if rows_to_delete:
        if st.button(f"🗑️ Delete {len(rows_to_delete)} Selected Row(s)", type="secondary"):
            st.session_state.questions_data = st.session_state.questions_data.drop(rows_to_delete).reset_index(drop=True)
            st.rerun()
    
    # Display as editable dataframe
    st.markdown("---")
    st.markdown("### 📊 Editable Table View")
    edited_df = st.data_editor(
        st.session_state.questions_data,
        use_container_width=True,
        num_rows="dynamic",
        column_config={
            "Question": st.column_config.TextColumn("Question", width="medium"),
            "Answer": st.column_config.TextColumn("Answer", width="large"),
            "Bloom's Taxonomy Level": st.column_config.TextColumn("Bloom's Taxonomy Level", width="small")
        }
    )
    
    # Update session state if edited
    if not edited_df.equals(st.session_state.questions_data):
        st.session_state.questions_data = edited_df
    
    # Copy and download section
    st.markdown("---")
    col_a, col_b, col_c = st.columns([2, 1, 1])
    
    formatted_text = dataframe_to_text(st.session_state.questions_data)
    
    with col_a:
        st.text_area(
            "Copy the content below:",
            value=formatted_text,
            height=200,
            key="output_text"
        )
    
    with col_b:
        st.markdown("### 📋 Copy")
        if st.button("📄 Copy Table Format", use_container_width=True):
            st.code(formatted_text, language="text")
            st.info("👆 Select and copy (Ctrl+C)")
    
    with col_c:
        st.markdown("### 💾 Download")
        st.download_button(
            label="Download TXT",
            data=formatted_text,
            file_name="questions_and_answers.txt",
            mime="text/plain",
            use_container_width=True
        )
        
        csv = st.session_state.questions_data.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name="questions_and_answers.csv",
            mime="text/csv",
            use_container_width=True
        )

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666;">
    <p>💡 Tip: Make sure your OpenAI API key has sufficient credits and proper permissions.</p>
    <p>📝 Note: Default examples change based on selected Bloom's level (Remember, Understand, Apply)</p>
</div>
""", unsafe_allow_html=True)