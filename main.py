# from app.services.rag_agent import MedicalRAGAgent
# from app.services.llm import LLMService

# # Initialize on startup
# rag_agent = None

# @app.on_event("startup")
# async def startup_event():
#     global rag_agent, llm_service
    
#     # Initialize LLM
#     llm_service = LLMService(model="tinyllama")
    
#     # Initialize RAG Agent with LLM
#     rag_agent = MedicalRAGAgent(llm_service=llm_service)
    
#     logging.info("✅ RAG Agent with AI search initialized")

# @app.post("/api/chat", response_model=ChatResponse)
# async def chat(request: ChatRequest, db: Session = Depends(get_db)):
#     start_time = time.time()
    
#     # Step 1: Intent Classification
#     intent_result = intent_classifier.predict(request.message)
#     intent_tag = intent_result.get('intent')
#     confidence = intent_result.get('confidence', 0)
    
#     response_data = None
#     source = None
    
#     # Step 2: Route based on confidence
#     if confidence > 0.7:
#         # HIGH CONFIDENCE: Execute directly (OpenFDA, DB queries)
#         if intent_tag == "adverse_drug":
#             drug_name = extract_drug_name(request.message)
#             if drug_name:
#                 response_data = await openfda_service.get_drug_info(drug_name)
#                 source = "api"
#             else:
#                 response_data = {"response": "Please specify a drug name."}
#                 source = "intent"
        
#         # ... other high-confidence handlers ...
    
#     elif confidence > 0.3:
#         # MEDIUM CONFIDENCE: Try RAG agent
#         rag_result = rag_agent.query(request.message, use_agent=True)
        
#         if rag_result['answer']:
#             response_data = {
#                 'response': rag_result['answer'],
#                 'sources': rag_result['sources']
#             }
#             source = rag_result['source']  # 'cached' or 'agent'
#         else:
#             # RAG failed, return helpful message
#             response_data = {
#                 'response': "I couldn't find reliable information on that. Try asking about specific drugs, pharmacies, or hospitals."
#             }
#             source = "fallback"
    
#     else:
#         # LOW CONFIDENCE: Direct helpful message
#         response_data = {
#             'response': "I'm not sure I understand. Try: 'Check adverse reactions for aspirin' or 'Find pharmacy in Westlands'"
#         }
#         source = "fallback"
    
#     # Build response
#     response_time_ms = int((time.time() - start_time) * 1000)
    
#     chat_response = ChatResponse(
#         response=response_data.get('response'),
#         intent=intent_tag,
#         confidence=confidence,
#         source=source,
#         response_time_ms=response_time_ms,
#         cached=rag_result.get('cached', False) if source in ['cached', 'agent'] else False
#     )
    
#     # Log query
#     log_query(
#         db=db,
#         user_id=request.user_id,
#         query=request.message,
#         intent=intent_tag,
#         confidence=confidence,
#         response=response_data.get('response'),
#         source=source,
#         response_time_ms=response_time_ms
#     )
    
#     return chat_response

# # New endpoint: RAG stats
# @app.get("/api/rag/stats")
# async def rag_stats():
#     """Get RAG agent statistics"""
#     return rag_agent.get_stats()



# def main():
#     print("Hello from chatbot!")


# if __name__ == "__main__":
#     main()
