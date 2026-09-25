import azure.functions as func

import logging


function_app = func.FunctionApp(
    http_auth_level = func.AuthLevel.FUNCTION
)




@function_app.route(route="hello", methods=["GET"])
def hello(req: func.HttpRequest) -> func.HttpResponse:
    name = req.params.get("name", "world")
    logging.info("hello called with name=%s", name)
    return func.HttpResponse(f"Hello, {name}!")