from fastapi import APIRouter, Depends, FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.origins import reject_cross_origin
from app.routers import auth, health, items, lists

app = FastAPI(title="Warm-Up API")


@app.exception_handler(RequestValidationError)
def validation_error(request: Request, error: RequestValidationError) -> JSONResponse:
    """FastAPI's usual 422, without repeating the input, which can be a password."""
    detail = [{key: entry[key] for key in ("type", "loc", "msg")} for entry in error.errors()]
    return JSONResponse({"detail": detail}, status.HTTP_422_UNPROCESSABLE_CONTENT)


api = APIRouter(prefix="/api", dependencies=[Depends(reject_cross_origin)])
api.include_router(health.router)
api.include_router(auth.router)
api.include_router(lists.router)
api.include_router(items.router)

app.include_router(api)
