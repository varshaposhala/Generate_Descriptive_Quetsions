import streamlit as st
from openai import OpenAI
import pandas as pd
import re

st.set_page_config(page_title="Question Generator", layout="wide")

st.title("📚 AI Question & Answer Generator")
st.markdown("Generate short and long answer questions across all Bloom's Taxonomy levels")

# Initialize session state for storing questions
if 'questions_data' not in st.session_state:
    st.session_state.questions_data = None

# Default examples for different answer types
DEFAULT_EXAMPLES = {
    "short": """Q1. What does the floor division operator // do in Python?
Answer: The floor division operator // in Python performs division and returns the largest integer less than or equal to the result, rounding down to the nearest whole number.""",
    
    "long": """Q1. Explain the concept of indentation in Python and discuss its importance in Python programming.
Answer: Indentation in Python refers to the spaces or tabs at the beginning of a code line. It is crucial because Python uses indentation to define code blocks and scope, unlike other languages that use braces or keywords. Proper indentation is essential for the following reasons:
1. Code Structure: It defines the structure of loops, functions, classes, and conditional statements
2. Readability: Makes code more readable and maintainable
3. Error Prevention: Incorrect indentation leads to IndentationError
4. Logic Control: Affects program flow and execution
Python's indentation requirement enforces clean, consistent code formatting across all Python programs."""
}

# Sidebar for API Key
with st.sidebar:
    st.header("⚙️ Configuration")
    api_key = st.text_input("OpenAI API Key", type="password", help="Enter your OpenAI API key")
    st.markdown("---")
    st.markdown("### Bloom's Taxonomy Levels")
    st.markdown("""
    - **Remember**: Recall concepts taught in class
    - **Understand**: Comprehension of concepts
    - **Apply**: Use knowledge to solve problems
    - **Analyze**: Identify and interpret relationships
    - **Evaluate**: Make decisions based on knowledge
    - **Create**: Develop new ideas and solutions
    """)

# Main input section
col1, col2 = st.columns(2)

with col1:
    short_marks = st.number_input("Marks for Short Answer Questions", min_value=1, max_value=20, value=2, step=1)
    long_marks = st.number_input("Marks for Long Answer Questions", min_value=1, max_value=50, value=5, step=1)

with col2:
    num_short = st.number_input("Number of Short Answer Questions per Level", min_value=1, max_value=10, value=2, step=1)
    num_long = st.number_input("Number of Long Answer Questions per Level", min_value=1, max_value=10, value=2, step=1)

st.info(f"📊 Total Questions: {(num_short + num_long) * 6} ({num_short + num_long} per Bloom level × 6 levels)")

# Topics section
st.markdown("---")
topics = st.text_area(
    "Topics (one per line or comma-separated)",
    height=100,
    placeholder="e.g., Data Structures, Algorithms, Database Management"
)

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
st.subheader("📝 Question & Answer Format Examples")

col_ex1, col_ex2 = st.columns(2)

with col_ex1:
    st.markdown("**Short Answer Example:**")
    short_example = st.text_area(
        "Short answer format",
        value=DEFAULT_EXAMPLES["short"],
        height=150,
        help="Example for short answer questions",
        key="short_ex"
    )

with col_ex2:
    st.markdown("**Long Answer Example:**")
    long_example = st.text_area(
        "Long answer format",
        value=DEFAULT_EXAMPLES["long"],
        height=150,
        help="Example for long answer questions",
        key="long_ex"
    )

def parse_questions_to_dataframe(content, bloom_level, answer_type, marks):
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
        q_match = re.match(r'^Q(\d+)\.\s*(.+?)$', line, re.IGNORECASE)
        if q_match:
            # Save previous question if exists
            if current_question:
                questions.append({
                    'Question': current_question['text'],
                    'Answer': '\n'.join(current_answer).strip(),
                    'Marks': marks,
                    'Answer Type': answer_type,
                    "Bloom's Taxonomy Level": bloom_level
                })
            
            # Start new question
            q_text = q_match.group(2).strip()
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
            'Marks': marks,
            'Answer Type': answer_type,
            "Bloom's Taxonomy Level": bloom_level
        })
    
    return pd.DataFrame(questions)

def dataframe_to_text(df):
    """Convert dataframe to tab-separated format for direct spreadsheet paste"""
    text_parts = []
    text_parts.append("Question\tAnswer\tMarks\tAnswer Type\tBloom's Taxonomy Level")
    
    for idx, row in df.iterrows():
        question = row['Question'].replace('\n', ' ').replace('\t', ' ')
        answer = row['Answer'].replace('\n', ' ').replace('\t', ' ')
        marks = row['Marks']
        answer_type = row['Answer Type']
        bloom_level = row["Bloom's Taxonomy Level"]
        text_parts.append(f"{question}\t{answer}\t{marks}\t{answer_type}\t{bloom_level}")
    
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
            
            bloom_levels = ["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"]
            
            bloom_definitions = {
                "Remember": "Frame questions that require students to recall concepts taught in class.",
                "Understand": "Frame questions that assess students' comprehension of the concepts covered in class.",
                "Apply": "Frame questions where students need to use the knowledge acquired in class to solve problems or scenarios.",
                "Analyze": "Frame questions that encourage students to identify and interpret new ideas or relationships introduced in the course.",
                "Evaluate": "Frame questions that require students to make decisions based on the knowledge and concepts learned in class.",
                "Create": "Frame questions that challenge students to develop new ideas, solutions, or concepts using the material taught in the syllabus."
            }
            
            all_questions = []
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            total_iterations = len(bloom_levels) * 2  # 2 types per level (short and long)
            current_iteration = 0
            
            for bloom_level in bloom_levels:
                bloom_definition = bloom_definitions[bloom_level]
                
                # Generate SHORT answer questions
                status_text.text(f"Generating SHORT answer questions for {bloom_level} level...")
                
                short_prompt = f"""Generate {num_short} SHORT ANSWER questions and answers based on the following criteria:

- Marks per Question: {short_marks}
- Number of Questions: {num_short}
- Answer Type: SHORT ANSWER
- Bloom's Taxonomy Level: {bloom_level}
- Bloom's Level Definition: {bloom_definition}

{content_source}

Requirements:
1. Generate exactly {num_short} SHORT answer questions, each worth {short_marks} marks
2. Focus on the {bloom_level} level of Bloom's Taxonomy
3. {content_instruction}
4. SHORT answers should be concise, typically 2-4 sentences or 50-100 words
5. Questions should be direct and focused
6. Answers should be brief but complete for {short_marks} marks
7. Generate unique, diverse questions that avoid repetition
8. No open ended questions
9. Generate questions and answers within the specified syllabus only

{f'Additional Guidelines:{chr(10)}{additional_comments}' if additional_comments.strip() else ''}

Follow this format for SHORT answer questions:
{short_example}

Format each question as:
Q[number]. [Question text]
Answer: [Concise answer appropriate for {short_marks} marks]

Generate diverse and unique questions. Strictly follow all requirements above."""

                response_short = client.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {"role": "system", "content": f"You are an expert educator who creates high-quality SHORT answer exam questions and model answers based on Bloom's Taxonomy levels. You specialize in creating concise questions at the {bloom_level} level."},
                        {"role": "user", "content": short_prompt}
                    ],
                    temperature=0.7,
                    max_tokens=2000
                )
                
                short_df = parse_questions_to_dataframe(
                    response_short.choices[0].message.content,
                    bloom_level,
                    "Short Answer",
                    short_marks
                )
                all_questions.append(short_df)
                
                current_iteration += 1
                progress_bar.progress(current_iteration / total_iterations)
                
                # Generate LONG answer questions
                status_text.text(f"Generating LONG answer questions for {bloom_level} level...")
                
                long_prompt = f"""Generate {num_long} LONG ANSWER questions and answers based on the following criteria:

- Marks per Question: {long_marks}
- Number of Questions: {num_long}
- Answer Type: LONG ANSWER
- Bloom's Taxonomy Level: {bloom_level}
- Bloom's Level Definition: {bloom_definition}

{content_source}

Requirements:
1. Generate exactly {num_long} LONG answer questions, each worth {long_marks} marks
2. Focus on the {bloom_level} level of Bloom's Taxonomy
3. {content_instruction}
4. LONG answers should be comprehensive and detailed, typically 150-300 words
5. Questions should be in-depth and require elaborate explanations
6. Answers should include multiple points, examples, and thorough explanations
7. Generate unique, diverse questions that avoid repetition
8. No open ended questions
9. Generate questions and answers within the specified syllabus only

{f'Additional Guidelines:{chr(10)}{additional_comments}' if additional_comments.strip() else ''}

Follow this format for LONG answer questions:
{long_example}

Format each question as:
Q[number]. [Question text]
Answer: [Detailed, comprehensive answer appropriate for {long_marks} marks]

Generate diverse and unique questions. Strictly follow all requirements above."""

                response_long = client.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {"role": "system", "content": f"You are an expert educator who creates high-quality LONG answer exam questions and model answers based on Bloom's Taxonomy levels. You specialize in creating comprehensive questions at the {bloom_level} level."},
                        {"role": "user", "content": long_prompt}
                    ],
                    temperature=0.7,
                    max_tokens=3500
                )
                
                long_df = parse_questions_to_dataframe(
                    response_long.choices[0].message.content,
                    bloom_level,
                    "Long Answer",
                    long_marks
                )
                all_questions.append(long_df)
                
                current_iteration += 1
                progress_bar.progress(current_iteration / total_iterations)
            
            # Combine all questions
            st.session_state.questions_data = pd.concat(all_questions, ignore_index=True)
            
            progress_bar.empty()
            status_text.empty()
            st.success(f"✅ Generated {len(st.session_state.questions_data)} Questions Successfully!")
            st.balloons()
                
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            st.info("Please check your API key and try again.")

# Display results if available
if st.session_state.questions_data is not None and not st.session_state.questions_data.empty:
    st.markdown("---")
    st.markdown("### 📋 Generated Questions & Answers")
    
    # Summary statistics
    col_s1, col_s2, col_s3, col_s4 = st.columns(4)
    with col_s1:
        st.metric("Total Questions", len(st.session_state.questions_data))
    with col_s2:
        short_count = len(st.session_state.questions_data[st.session_state.questions_data['Answer Type'] == 'Short Answer'])
        st.metric("Short Answer", short_count)
    with col_s3:
        long_count = len(st.session_state.questions_data[st.session_state.questions_data['Answer Type'] == 'Long Answer'])
        st.metric("Long Answer", long_count)
    with col_s4:
        total_marks = st.session_state.questions_data['Marks'].sum()
        st.metric("Total Marks", total_marks)
    
    st.markdown("---")
    
    # Filter options
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        filter_bloom = st.multiselect(
            "Filter by Bloom's Level",
            options=st.session_state.questions_data["Bloom's Taxonomy Level"].unique(),
            default=st.session_state.questions_data["Bloom's Taxonomy Level"].unique()
        )
    with col_f2:
        filter_type = st.multiselect(
            "Filter by Answer Type",
            options=st.session_state.questions_data['Answer Type'].unique(),
            default=st.session_state.questions_data['Answer Type'].unique()
        )
    
    # Apply filters
    filtered_df = st.session_state.questions_data[
        (st.session_state.questions_data["Bloom's Taxonomy Level"].isin(filter_bloom)) &
        (st.session_state.questions_data['Answer Type'].isin(filter_type))
    ]
    
    # Create a copy for display with checkboxes for deletion
    display_df = filtered_df.copy()
    
    # Display the dataframe with checkboxes for deletion
    st.markdown("**Select rows to delete:**")
    
    # Create columns for the table header
    col_check, col_q, col_a, col_m, col_at, col_b = st.columns([0.3, 2.5, 3.5, 0.5, 0.8, 1])
    with col_check:
        st.markdown("**Del**")
    with col_q:
        st.markdown("**Question**")
    with col_a:
        st.markdown("**Answer**")
    with col_m:
        st.markdown("**Marks**")
    with col_at:
        st.markdown("**Type**")
    with col_b:
        st.markdown("**Bloom's Level**")
    
    st.markdown("---")
    
    # Track which rows to delete
    rows_to_delete = []
    
    # Display each row with a checkbox
    for idx, row in display_df.iterrows():
        col_check, col_q, col_a, col_m, col_at, col_b = st.columns([0.3, 2.5, 3.5, 0.5, 0.8, 1])
        
        with col_check:
            if st.checkbox("", key=f"check_{idx}", label_visibility="collapsed"):
                rows_to_delete.append(idx)
        
        with col_q:
            st.markdown(f"{row['Question']}")
        
        with col_a:
            st.markdown(f"{row['Answer']}")
        
        with col_m:
            st.markdown(f"{row['Marks']}")
        
        with col_at:
            type_emoji = "📝" if row['Answer Type'] == "Short Answer" else "📄"
            st.markdown(f"{type_emoji}")
        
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
            "Marks": st.column_config.NumberColumn("Marks", width="small", min_value=1, max_value=100),
            "Answer Type": st.column_config.SelectboxColumn(
                "Answer Type",
                width="small",
                options=["Short Answer", "Long Answer"]
            ),
            "Bloom's Taxonomy Level": st.column_config.SelectboxColumn(
                "Bloom's Taxonomy Level",
                width="medium",
                options=["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"]
            )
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
    <p>💡 Tip: The app generates equal numbers of short and long answer questions for each of the 6 Bloom's Taxonomy levels.</p>
    <p>📝 Note: You can edit, filter, and delete questions after generation.</p>
</div>
""", unsafe_allow_html=True)
