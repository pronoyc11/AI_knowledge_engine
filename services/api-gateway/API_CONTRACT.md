Task A — Document the API contract (10 min)
Create:

services/api-gateway/API_CONTRACT.md

Document these endpoints:
Endpoint	Method	Expected result
/health	GET	200 — gateway health
##Request:
A get request.
##Response: 
status_code: 200
body: A JSON object 
{
    status: "healthy",
    service: "api-gateway",
}

/api/analyze	POST	200 — successful analysis
##Request:
A POST request.
##Response: 
status_code: 200
body: A JSON object 
{
Successfull Analysis Result with required field
}
/api/analyze	POST	400 — invalid client input
##Request:
A POST request.
##Response: 
status_code: 400
body: A JSON object 
{
    The Error body For a invalid Client Input
}
/api/analyze	POST	422 — upstream validation error, if applicable
##Request:
A POST request.
##Response: 
status_code: 422
body: A JSON object 
{
    An Upstream Pydantic Validation Error from Fast API
}
/api/analyze	POST	502 — invalid upstream response or upstream server error

/api/analyze	POST	503 — upstream unreachable
Document the request body and the actual success response fields returned by your FastAPI service. Inspect your existing code; do not invent response fields.


Task F — Review and record (10 min)
Update API_CONTRACT.md with:
- Your final response structure.
- The error mapping you implemented.
- Any assumptions or limitations.
- The commands required to run both services.
Do not add retries or timeouts today. Those belong to a later reliability lesson.