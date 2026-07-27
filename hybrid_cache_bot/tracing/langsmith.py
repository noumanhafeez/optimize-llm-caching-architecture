from langsmith import traceable



@traceable(
    name="Hybrid Cache Request"
)
def trace_request():

    return True