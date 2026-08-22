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

```
