# PPT-EA

#### Introduction  
PPT-EA is an LLM-powered PPT generation tool that enables users to rapidly create PPT templates through natural language conversations and intelligently populate or modify PPT content.

![PPT Generation](.docs/pic/ppt_generation.png)

#### Key Features
- Supports natural language dialogue for generating PPT outlines and initiating PPT creation tasks.
- Supports document embedding—generate PPT outlines and content based on uploaded documents.
- Works with any PPT template: no specific template requirements; simply upload your preferred template to generate a customized PPT.

#### Software Architecture

**Backend Execution Flow:**  
![Backend Execution Flow](.docs/pic/backend_process.png)

**Functional Module Diagram:**  
![Functional Modules](.docs/pic/modules.png)

The system includes the following modules:

- **User Management**
  - User registration
  - User login
  - User profile editing

- **LLM & API Key Management**
  - LLM model selection
  - API key management
  - Set the currently active LLM model

- **Conversation Management**
  - Create conversation
  - Conversation list
  - Conversation details
  - Delete conversation
  - Document embedding
  - Outline generation
    - Standard outline generation
    - Document-embedded outline generation

- **Document Management**
  - Upload document
  - Document list
  - Delete document

- **Template Management**
  - Upload template
  - Template list
  - Delete template

- **PPT Generation**
  - PPT creation
    - Standard PPT generation
    - Document-embedded PPT generation
  - PPT download

---

**PPT Outline Generation Workflow:**  
![PPT Outline Generation Flow](.docs/pic/framework_process.png)

The system follows different generation paths depending on whether a document is provided:
- If a document is attached, it performs **document embedding**.
- Otherwise, it uses **standard outline generation**.

During the first conversation with a document, a vector database is created and stored locally. Subsequent edits and generations leverage this vector database to enrich content with document-derived context.

---

**PPT Template-Based Generation Workflow:**  
![PPT Template Generation Flow](.docs/pic/generation_process.png)

The system first analyzes the structure of the uploaded PPT template, parsing elements and content on each slide. It then generates a **PPT replacement plan** based on the generated outline.

This replacement plan matches the outline content with the template structure to create substitution rules. The system applies these rules to replace placeholder content in the template, producing the final PPT.

Each slide is processed individually. Content is filled using prompts combined with the LLM:
- For **document-based PPTs**, the replacement plan is derived from the embedded document.
- For **standard PPTs**, the plan is based on the conversation history.

#### Development Environment
- **Programming Language**: Python 3.11.10  
- **Web Framework**: Flask  
- **Database**: MySQL 8.0.27  
- **Vector Database**: Chroma  

#### Installation Guide

1. **Install dependencies**:
    ```shell
    pip install -r requirements.txt
    ```

2. **Import the database schema**  
   The SQL file is located at `deploy/ppt_ea.sql`.

3. **Configure settings**  
   Edit the file `config/develop_config.conf`:

   **Database configuration**:
    ```ini
    [DATABASE]
    dialect = mysql
    driver = pymysql
    username = xxx
    password = xxx
    host = xxx.xxx.xxx.xxx
    port = 3306
    database = xxx
    ```

   **Embedding model configuration** (currently uses ZhiPu AI):
    ```ini
    [EMBEDDING]
    embedding_model = zhipu
    embedding_api_key = xxx
    ```

4. **Start the service**:
    ```shell
    python manage.py
    ```

#### Usage Instructions

1. **Frontend repository**: [fronted-PPT-EA](https://gitee.com/expse/fronted-ppt-ea)
2. After creating a new user, you must go to **Settings → API Management** to select an LLM and configure its API key before starting a conversation.
3. When creating a new conversation:
   - If you attach a document, the system automatically performs **document-embedded outline generation**.
   - If no document is attached, it uses **standard outline generation**.
4. Once a document has been attached in a conversation history, all subsequent interactions in that conversation will automatically use document embedding.
5. To generate a PPT, you must first upload a template via **Settings → Template Management**.
6. PPT generation takes time. After generation completes, you can click the **Download** button in the conversation list to access the download page and retrieve your PPT.

#### Project Structure
```text
├─api_1_0             # API routes
├─app                 # Application configuration
├─config              # Configuration files
├─controller          # Controllers
├─db                  # Vector database storage
│  └─vectors
├─deploy              # Deployment files
├─llm                 # LLM integration
│  ├─embeddings       # Embedding models
│  └─models           # Chat models
├─logs                # Log files
├─models              # Database models
├─service             # Business logic layer
├─test                # Test scripts
├─uploads             # Uploaded files
│  ├─documents        # User-uploaded documents
│  ├─generation       # Generated PPTs
│  └─templates        # PPT templates
└─utils               # Utility functions
```

#### UI Overview

1. **Template Management** – Upload and manage PPT templates  
   ![Template Management](.docs/pic/template_management.png)

2. **PPT Generation** – Input your request to generate a PPT  
   ![PPT Generation](.docs/pic/ppt_generation.png)

3. **Document Embedding** – Use uploaded documents as a knowledge base for PPT creation  
   ![Document Embedding](.docs/pic/document_embedding.png)

4. **PPT Download Page**  
   ![PPT Download](.docs/pic/ppt_download.png)

5. **Sample Output**  
   ![Generated Result Example](.docs/pic/result_0.png)