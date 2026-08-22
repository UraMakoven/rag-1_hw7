```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	classify_request(classify_request)
	vacation_workflow(vacation_workflow)
	business_trip_workflow(business_trip_workflow)
	clarification(clarification)
	__end__([<p>__end__</p>]):::last
	__start__ -. &nbsp;business_trip&nbsp; .-> business_trip_workflow;
	__start__ -.-> clarification;
	__start__ -.-> classify_request;
	__start__ -. &nbsp;vacation&nbsp; .-> vacation_workflow;
	classify_request -.-> business_trip_workflow;
	classify_request -.-> clarification;
	classify_request -.-> vacation_workflow;
	business_trip_workflow --> __end__;
	clarification --> __end__;
	vacation_workflow --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc

    classDef first fill:#DCFCE7,stroke:#16A34A,stroke-width:2px,color:#166534;
    classDef last fill:#DCFCE7,stroke:#16A34A,stroke-width:2px,color:#166534;

    classDef classifier fill:#FFE0B2,stroke:#E65100,stroke-width:2px,color:#222222;
    classDef workflow fill:#BBDEFB,stroke:#1565C0,stroke-width:2px,color:#222222;
    classDef clarificationNode fill:#FFF9C4,stroke:#F9A825,stroke-width:2px,color:#222222;

    class classify_request classifier;
    class vacation_workflow,business_trip_workflow workflow;
    class clarification clarificationNode;
    
```
