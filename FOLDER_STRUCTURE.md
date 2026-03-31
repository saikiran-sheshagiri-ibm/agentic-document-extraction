agentic-document-extraction/
│
├── README.md
├── pyproject.toml
├── requirements.txt
├── .env.example
├── .gitignore
│
├── infra/                              # Infrastructure as Code
│   ├── bicep/
│   │   ├── main.bicep
│   │   ├── modules/
│   │   │   ├── cosmos.bicep
│   │   │   ├── storage.bicep
│   │   │   ├── container-apps.bicep
│   │   │   ├── document-intelligence.bicep
│   │   │   ├── openai.bicep
│   │   │   └── monitoring.bicep
│   │   └── parameters/
│   │       ├── dev.bicepparam
│   │       ├── staging.bicepparam
│   │       └── prod.bicepparam
│   └── scripts/
│       ├── deploy.sh
│       └── setup-local.sh
│
├── src/
│   ├── __init__.py
│   │
│   ├── ingestion/                      # Document Ingestion Layer
│   │   ├── __init__.py
│   │   ├── blob_handler.py
│   │   ├── file_normalizer.py
│   │   └── triggers/
│   │       ├── __init__.py
│   │       ├── http_trigger.py
│   │       ├── blob_trigger.py
│   │       └── queue_trigger.py
│   │
│   ├── orchestration/                  # Azure Durable Tasks Orchestration
│   │   ├── __init__.py
│   │   ├── workflows/
│   │   │   ├── __init__.py
│   │   │   ├── document_processing_workflow.py
│   │   │   ├── kyc_workflow.py
│   │   │   ├── loan_processing_workflow.py
│   │   │   └── invoice_workflow.py
│   │   ├── activities/
│   │   │   ├── __init__.py
│   │   │   ├── classify_activity.py
│   │   │   ├── extract_activity.py
│   │   │   ├── validate_activity.py
│   │   │   └── enrich_activity.py
│   │   └── scheduler/
│   │       ├── __init__.py
│   │       └── durable_task_scheduler.py
│   │
│   ├── agents/                         # Azure Agentic Framework / Multi-Agent
│   │   ├── __init__.py
│   │   ├── base_agent.py
│   │   ├── agent_registry.py
│   │   ├── classification/
│   │   │   ├── __init__.py
│   │   │   ├── document_classifier_agent.py
│   │   │   └── routing_agent.py
│   │   ├── extraction/
│   │   │   ├── __init__.py
│   │   │   ├── field_extractor_agent.py
│   │   │   ├── table_extractor_agent.py
│   │   │   └── image_extractor_agent.py
│   │   ├── validation/
│   │   │   ├── __init__.py
│   │   │   ├── schema_validator_agent.py
│   │   │   └── cross_doc_validator_agent.py
│   │   └── enrichment/
│   │       ├── __init__.py
│   │       ├── data_normalizer_agent.py
│   │       └── metadata_enricher_agent.py
│   │
│   ├── document_intelligence/          # Azure Document Intelligence Integration
│   │   ├── __init__.py
│   │   ├── client.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── invoice_model.py
│   │   │   ├── receipt_model.py
│   │   │   ├── id_document_model.py
│   │   │   ├── tax_form_model.py
│   │   │   └── custom_model.py
│   │   └── batch_processor.py
│   │
│   ├── openai_services/                # Azure OpenAI Integration
│   │   ├── __init__.py
│   │   ├── client.py
│   │   ├── prompts/
│   │   │   ├── __init__.py
│   │   │   ├── classification_prompts.py
│   │   │   ├── extraction_prompts.py
│   │   │   └── validation_prompts.py
│   │   └── batch_inference.py
│   │
│   ├── semantic_kernel/                # Semantic Kernel (if needed)
│   │   ├── __init__.py
│   │   ├── kernel_config.py
│   │   ├── plugins/
│   │   │   ├── __init__.py
│   │   │   ├── document_plugin.py
│   │   │   └── validation_plugin.py
│   │   └── planners/
│   │       ├── __init__.py
│   │       └── extraction_planner.py
│   │
│   ├── config/                         # Configuration & Rules Engine
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   ├── tenant_config.py
│   │   ├── rules/
│   │   │   ├── __init__.py
│   │   │   ├── validation_rules.py
│   │   │   ├── business_rules.py
│   │   │   └── routing_rules.py
│   │   └── schemas/
│   │       ├── __init__.py
│   │       ├── kyc_schema.py
│   │       ├── loan_schema.py
│   │       ├── invoice_schema.py
│   │       └── tax_schema.py
│   │
│   ├── data/                           # Data Layer (Cosmos DB & Storage)
│   │   ├── __init__.py
│   │   ├── cosmos/
│   │   │   ├── __init__.py
│   │   │   ├── client.py
│   │   │   ├── repositories/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── document_repository.py
│   │   │   │   ├── extraction_result_repository.py
│   │   │   │   ├── tenant_repository.py
│   │   │   │   └── audit_repository.py
│   │   │   └── models/
│   │   │       ├── __init__.py
│   │   │       ├── document_record.py
│   │   │       ├── extraction_result.py
│   │   │       └── audit_log.py
│   │   └── storage/
│   │       ├── __init__.py
│   │       ├── blob_client.py
│   │       └── queue_client.py
│   │
│   ├── grounding/                      # Grounding & Traceability
│   │   ├── __init__.py
│   │   ├── coordinate_tracker.py
│   │   ├── source_linker.py
│   │   └── models/
│   │       ├── __init__.py
│   │       ├── bounding_box.py
│   │       └── grounding_metadata.py
│   │
│   ├── observability/                  # Monitoring & Logging
│   │   ├── __init__.py
│   │   ├── telemetry.py
│   │   ├── metrics.py
│   │   ├── tracing.py
│   │   └── health_check.py
│   │
│   └── api/                            # API Layer
│       ├── __init__.py
│       ├── main.py
│       ├── routes/
│       │   ├── __init__.py
│       │   ├── documents.py
│       │   ├── extractions.py
│       │   ├── workflows.py
│       │   └── health.py
│       ├── middleware/
│       │   ├── __init__.py
│       │   ├── auth.py
│       │   ├── tenant_context.py
│       │   └── error_handler.py
│       └── models/
│           ├── __init__.py
│           ├── requests.py
│           └── responses.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── unit/
│   │   ├── __init__.py
│   │   ├── test_agents/
│   │   ├── test_orchestration/
│   │   ├── test_document_intelligence/
│   │   └── test_validation/
│   ├── integration/
│   │   ├── __init__.py
│   │   ├── test_workflows/
│   │   ├── test_cosmos/
│   │   └── test_storage/
│   └── e2e/
│       ├── __init__.py
│       └── test_document_processing.py
│
├── docs/
│   ├── architecture/
│   │   ├── overview.md
│   │   ├── data-flow.md
│   │   └── diagrams/
│   ├── api/
│   │   └── openapi.yaml
│   ├── agents/
│   │   └── agent-design.md
│   └── deployment/
│       └── azure-setup.md
│
└── samples/
    ├── documents/                      # Sample test documents
    │   ├── invoices/
    │   ├── tax_forms/
    │   ├── id_documents/
    │   └── bank_statements/
    └── notebooks/
        ├── exploration.ipynb
        └── agent_testing.ipynb