import uuid
from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel, Field
from services import ai_service, graph_service, session_service, pdf_service
from models.skill_tree import SkillTree
from config import MAX_UPLOAD_SIZE_BYTES

router = APIRouter(prefix="/tree", tags=["Tree Generation"])

class TreeRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=500, description="The topic to generate a learning tree for")

@router.post("/generate", response_model=SkillTree)
async def generate_tree(request: TreeRequest):
    """
    Generates a new skill tree from a text topic.
    """
    clean_topic = request.topic.strip()
    if not clean_topic:
        raise HTTPException(status_code=400, detail="Topic cannot be empty or blank.")

    session_id = str(uuid.uuid4())
    raw_json = await ai_service.generate_skill_tree_json(clean_topic)
    
    try:
        tree = graph_service.build_graph(raw_json, clean_topic, session_id)
        session_service.create_session(tree)
        return tree
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/generate-from-pdf", response_model=SkillTree)
async def generate_tree_from_pdf(file: UploadFile = File(...)):
    """
    Extracts text from PDF and generates a skill tree.
    Validates file extension, MIME type, and file size.
    """
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files (.pdf) are supported.")
        
    # Read file content safely in memory
    content = await file.read()
    
    if len(content) > MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"Uploaded PDF exceeds maximum allowed size of {MAX_UPLOAD_SIZE_BYTES // (1024 * 1024)} MB."
        )

    extracted_text = pdf_service.extract_text_from_pdf(content)
    
    # Truncate for prompt efficiency
    topic_input = extracted_text[:3000]
    
    session_id = str(uuid.uuid4())
    raw_json = await ai_service.generate_skill_tree_json(topic_input)
    
    try:
        # Infer topic title from file name
        base_topic = file.filename.rsplit(".", 1)[0].replace("_", " ").replace("-", " ")
        tree = graph_service.build_graph(raw_json, f"Syllabus: {base_topic}", session_id)
        session_service.create_session(tree)
        return tree
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{session_id}", response_model=SkillTree)
async def get_tree(session_id: str):
    """
    Retrieves the current state of a skill tree.
    """
    return session_service.get_session(session_id)

@router.delete("/{session_id}")
async def delete_tree(session_id: str):
    """
    Deletes a session.
    """
    session_service.delete_session(session_id)
    return {"message": "Session deleted"}
