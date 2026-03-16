# Implementation Plan: Real Estate Management Chatbot

## Overview

This implementation plan breaks down the real estate chatbot system into incremental, manageable tasks. Each task builds on previous work, with testing integrated throughout to catch issues early. The plan follows a bottom-up approach: data models → core components → agents → orchestration → quality assurance.

## Tasks

- [ ] 1. Set up project structure and dependencies
  - Create Python project with proper directory structure (src/, tests/, config/)
  - Set up pyproject.toml or requirements.txt with all dependencies
  - Configure environment variables template (.env.example)
  - Set up pytest and hypothesis for testing
  - Create basic logging configuration
  - _Requirements: All (foundational)_

- [ ] 2. Implement core data models using Pydantic
  - [ ] 2.1 Create base data models
    - Implement Message, Intent, IntentType enum
    - Implement ConversationState model
    - Add validation rules and field constraints
    - _Requirements: 10.1, 10.5_
  
  - [ ]* 2.2 Write property test for data model validation
    - **Property: Data Model Validation**
    - **Validates: Requirements 10.1**
    - Test that invalid data is rejected by Pydantic validators
  
  - [ ] 2.3 Create lease and search-related models
    - Implement DocumentChunk with BM25, vector, and RRF scores
    - Implement LeaseResponse model
    - _Requirements: 1.1, 7.3_
  
  - [ ] 2.4 Create submission models
    - Implement Complaint model with category validation
    - Implement MaintenanceRequest model with issue type validation
    - Implement EmailResult model
    - _Requirements: 3.1, 3.4, 4.1, 4.4, 9.3_
  
  - [ ] 2.5 Create customer data models
    - Implement CustomerData, PaymentInfo, DebitOrderStatus models
    - Add field validation for payment amounts and account numbers
    - _Requirements: 2.1, 8.1_
  
  - [ ] 2.6 Create review and quality assurance models
    - Implement ReviewResult model with pass_reason, fail_reason, criteria_scores
    - Add validation for confidence scores and criteria scores
    - _Requirements: Quality Assurance_

- [ ] 3. Implement Fake Customer API
  - [ ] 3.1 Create FakeCustomerAPI class with simulated data
    - Implement data storage for 10+ simulated tenants
    - Implement get_lease_end_date, get_payment_info, get_debit_order_status methods
    - Add simulated response delay (100-500ms)
    - _Requirements: 8.1, 8.2, 8.3, 8.4_
  
  - [ ]* 3.2 Write property test for API data consistency
    - **Property 18: API Data Consistency**
    - **Validates: Requirements 8.2**
    - Test that querying same tenant multiple times returns identical data
  
  - [ ]* 3.3 Write property test for API response time
    - **Property 19: API Response Time Simulation**
    - **Validates: Requirements 8.3**
    - Test that all API calls complete within 100-500ms range
  
  - [ ]* 3.4 Write unit tests for Customer API
    - Test valid tenant ID returns data
    - Test invalid tenant ID returns not-found error
    - Test each data type (lease end date, payment info, debit order)

- [ ] 4. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 5. Implement Weaviate integration for lease documents
  - [ ] 5.1 Create Weaviate client wrapper
    - Implement connection to Weaviate instance
    - Create LeaseDocuments collection schema
    - Implement document ingestion method
    - _Requirements: 7.1_
  
  - [ ] 5.2 Implement hybrid search with RRF ranking
    - Implement BM25 keyword search
    - Implement vector semantic search
    - Implement RRF (Reciprocal Rank Fusion) ranking algorithm
    - Return top 3 chunks after RRF ranking
    - _Requirements: 7.2, 7.3, 7.4_
  
  - [ ]* 5.3 Write property test for hybrid search usage
    - **Property 14: Weaviate Hybrid Search Usage**
    - **Validates: Requirements 7.2**
    - Test that lease queries use both BM25 and vector search with RRF
  
  - [ ]* 5.4 Write property test for search result format
    - **Property 15: Search Result Format**
    - **Validates: Requirements 7.3**
    - Test that results include content, section, and scores
  
  - [ ]* 5.5 Write property test for top-K retrieval
    - **Property 16: Top-K Result Retrieval**
    - **Validates: Requirements 7.4**
    - Test that at most 3 chunks are returned
  
  - [ ]* 5.6 Write unit tests for Weaviate integration
    - Test connection to Weaviate
    - Test document ingestion
    - Test hybrid search returns combined results
    - Test RRF ranking produces correct ordering
    - Test handling of connection failures

- [ ] 6. Implement Email Router
  - [ ] 6.1 Create EmailRouter class
    - Implement SMTP configuration loading
    - Implement send_complaint method
    - Implement send_maintenance_request method
    - Implement email formatting with proper subject lines
    - Add error handling for SMTP failures
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5_
  
  - [ ]* 6.2 Write property test for email content completeness
    - **Property 10: Email Content Completeness**
    - **Validates: Requirements 9.3, 9.4**
    - Test that emails include all required fields and proper subject format
  
  - [ ]* 6.3 Write unit tests for Email Router
    - Test complaint email sent to correct recipient
    - Test maintenance email sent to correct recipient
    - Test email subject line format
    - Test email body contains all required fields
    - Test SMTP failure returns error status

- [ ] 7. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 8. Implement Intent Recognizer Agent
  - [ ] 8.1 Create IntentRecognizerAgent class
    - Implement LLM-based intent classification with few-shot prompting
    - Implement confidence scoring
    - Implement clarification request for low confidence (<0.7)
    - Implement route_to_agent method
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6_
  
  - [ ]* 8.2 Write property test for intent classification coverage
    - **Property 5: Intent Classification Coverage**
    - **Validates: Requirements 5.1**
    - Test that all messages get classified or trigger clarification
  
  - [ ]* 8.3 Write property test for intent-based routing
    - **Property 4: Intent-Based Routing**
    - **Validates: Requirements 2.1, 5.2, 5.3, 5.4, 5.5**
    - Test that each intent type routes to correct agent
  
  - [ ]* 8.4 Write unit tests for Intent Recognizer
    - Test specific example messages for each intent type
    - Test ambiguous messages trigger clarification
    - Test edge case: empty message
    - Test edge case: very long message

- [ ] 9. Implement Lease Retrieval Agent
  - [ ] 9.1 Create LeaseRetrievalAgent class
    - Implement retrieve_lease_info using Weaviate hybrid search
    - Implement response synthesis from multiple chunks
    - Implement fallback handling for no results
    - Implement format_response method
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 7.5_
  
  - [ ]* 9.2 Write property test for lease question retrieval
    - **Property 1: Lease Question Retrieval**
    - **Validates: Requirements 1.1**
    - Test that lease questions query Weaviate and return results
  
  - [ ]* 9.3 Write property test for search result ranking
    - **Property 2: Search Result Ranking**
    - **Validates: Requirements 1.4**
    - Test that results are ordered by score descending
  
  - [ ]* 9.4 Write property test for response synthesis
    - **Property 17: Response Synthesis Completeness**
    - **Validates: Requirements 7.5**
    - Test that all retrieved chunks are incorporated in response
  
  - [ ]* 9.5 Write unit tests for Lease Retrieval Agent
    - Test example: "What is the pet policy?" retrieves pet sections
    - Test example: Query with no results returns fallback message
    - Test edge case: Weaviate connection failure

- [ ] 10. Implement Customer Data Agent
  - [ ] 10.1 Create CustomerDataAgent class
    - Implement get_tenant_data using FakeCustomerAPI
    - Implement format_data_response method
    - Implement error handling for unknown tenant IDs
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_
  
  - [ ]* 10.2 Write unit tests for Customer Data Agent
    - Test valid tenant ID returns formatted data
    - Test invalid tenant ID returns error message
    - Test each data type (lease end date, payment info, debit order)

- [ ] 11. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 12. Implement Complaint Agent
  - [ ] 12.1 Create ComplaintAgent class
    - Implement multi-turn data collection for complaint details
    - Implement collect_complaint_details method
    - Implement confirm_submission method
    - Implement submit_complaint using EmailRouter
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6_
  
  - [ ]* 12.2 Write property test for required field collection
    - **Property 6: Required Field Collection**
    - **Validates: Requirements 3.1, 3.4**
    - Test that all required fields are collected before submission
  
  - [ ]* 12.3 Write property test for submission confirmation flow
    - **Property 7: Submission Confirmation Flow**
    - **Validates: Requirements 3.2**
    - Test that confirmation is presented before submission
  
  - [ ]* 12.4 Write property test for email sending on confirmation
    - **Property 8: Email Sending on Confirmation**
    - **Validates: Requirements 3.3, 9.1**
    - Test that confirmed complaints trigger email send
  
  - [ ]* 12.5 Write property test for success confirmation message
    - **Property 9: Success Confirmation Message**
    - **Validates: Requirements 3.5**
    - Test that successful submissions return confirmation
  
  - [ ]* 12.6 Write unit tests for Complaint Agent
    - Test complete complaint flow sends email
    - Test email failure returns error message
    - Test edge case: user abandons flow mid-way

- [ ] 13. Implement Maintenance Agent
  - [ ] 13.1 Create MaintenanceAgent class
    - Implement multi-turn data collection for maintenance details
    - Implement collect_maintenance_details method
    - Implement confirm_submission method
    - Implement submit_request using EmailRouter
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6_
  
  - [ ]* 13.2 Write property tests for maintenance agent
    - Reuse property tests 6-9 for maintenance requests
    - **Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5**
  
  - [ ]* 13.3 Write unit tests for Maintenance Agent
    - Test complete maintenance flow sends email
    - Test email failure returns error message
    - Test edge case: missing required field prompts for field

- [ ] 14. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 15. Implement Reviewer Node
  - [ ] 15.1 Create ReviewerNode class
    - Implement review_response method using LLM
    - Implement check_accuracy, check_completeness, check_relevance methods
    - Generate detailed pass_reason or fail_reason
    - Calculate individual criteria_scores
    - Return ReviewResult with full traceability information
    - _Requirements: Quality Assurance_
  
  - [ ]* 15.2 Write property test for response review
    - **Property 20: Response Review Before Delivery**
    - **Validates: Quality Assurance**
    - Test that all responses pass through Reviewer Node
  
  - [ ]* 15.3 Write unit tests for Reviewer Node
    - Test accurate response passes review with pass_reason
    - Test inaccurate response fails with fail_reason and issues
    - Test incomplete response fails with completeness issue
    - Test response with hallucination fails review
    - Test criteria_scores are populated for all criteria

- [ ] 16. Implement Corrector Node
  - [ ] 16.1 Create CorrectorNode class
    - Implement correct_response method using review feedback
    - Implement apply_corrections for different issue types
    - Use criteria_scores to prioritize corrections
    - Implement single correction attempt limit
    - Add comprehensive logging for traceability
    - _Requirements: Quality Assurance_
  
  - [ ]* 16.2 Write property test for correction on review failure
    - **Property 21: Correction on Review Failure**
    - **Validates: Quality Assurance**
    - Test that failed reviews route to Corrector Node
  
  - [ ]* 16.3 Write property test for single correction attempt
    - **Property 22: Single Correction Attempt**
    - **Validates: Quality Assurance**
    - Test maximum one correction attempt per response
  
  - [ ]* 16.4 Write unit tests for Corrector Node
    - Test failed review generates corrected response
    - Test accuracy issue triggers re-query of source data
    - Test completeness issue adds missing information
    - Test correction attempt limit (max 1)
    - Test logging captures original, review, and corrected response

- [ ] 17. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 18. Implement LangGraph Orchestrator
  - [ ] 18.1 Create ChatbotOrchestrator class
    - Implement create_graph method defining state machine
    - Define all nodes: Intent, Lease, Customer, Complaint, Maintenance, Reviewer, Corrector
    - Define all edges including conditional routing from Reviewer
    - Implement process_message method
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_
  
  - [ ]* 18.2 Write property test for state persistence
    - **Property 11: State Persistence Across Transitions**
    - **Validates: Requirements 6.3, 6.4, 10.3**
    - Test that state is preserved across agent transitions
  
  - [ ]* 18.3 Write property test for conversation history
    - **Property 3: Conversation History Persistence**
    - **Validates: Requirements 1.5, 10.1**
    - Test that all messages are stored and accessible
  
  - [ ]* 18.4 Write property test for session isolation
    - **Property 12: Session Isolation**
    - **Validates: Requirements 6.6, 10.5**
    - Test that different sessions maintain independent states
  
  - [ ]* 18.5 Write property test for topic switch detection
    - **Property 13: Topic Switch Detection**
    - **Validates: Requirements 10.4**
    - Test that topic switches trigger reclassification
  
  - [ ]* 18.6 Write unit tests for LangGraph Orchestrator
    - Test all required agents exist in graph
    - Test lease question flow: Intent → Lease → Reviewer → Response
    - Test complaint flow: Intent → Complaint → Email → Reviewer → Response
    - Test review failure flow: Agent → Reviewer → Corrector → Response
    - Test agent error handling returns graceful message

- [ ] 19. Create sample lease documents and load into Weaviate
  - Create sample lease document with 10-15 sections
  - Cover common topics: pets, noise, maintenance, payments, termination, guests, parking
  - Chunk documents appropriately for retrieval
  - Load documents into Weaviate with embeddings
  - _Requirements: 7.1_

- [ ] 20. Implement conversation interface (CLI or API)
  - [ ] 20.1 Create simple CLI interface for testing
    - Implement command-line chat loop
    - Display conversation history
    - Handle session management
    - Add commands for testing different scenarios
  
  - [ ] 20.2 (Optional) Create REST API interface
    - Implement FastAPI endpoints for chat
    - Add session management endpoints
    - Add health check endpoint
    - Document API with OpenAPI/Swagger

- [ ] 21. Integration testing
  - [ ]* 21.1 Write integration tests for complete flows
    - Test complete lease question flow end-to-end
    - Test complete personal data flow end-to-end
    - Test complete complaint submission flow end-to-end
    - Test complete maintenance flow end-to-end
    - Test topic switch flow (lease → complaint)
    - Test multi-turn conversation with context
    - Test review and correction flow end-to-end

- [ ] 22. Final checkpoint and documentation
  - Ensure all tests pass (unit, property, integration)
  - Generate test coverage report (target >80%)
  - Create README with setup instructions
  - Document environment variables
  - Add usage examples
  - Create deployment guide (Docker)

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties
- Unit tests validate specific examples and edge cases
- The implementation follows a bottom-up approach: data → components → agents → orchestration
- Testing is integrated throughout to catch issues early
- The Reviewer and Corrector nodes ensure response quality before delivery
