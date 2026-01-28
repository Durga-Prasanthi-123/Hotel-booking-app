from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.core.config import settings
from app.api.v1.routes import auth, hotels, bookings, users, search, agent
from app.middlewares.security_headers import SecurityHeadersMiddleware
from app.middlewares.request_validation import RequestValidationMiddleware
from app.middlewares.logging_middleware import LoggingMiddleware
from app.db.indexes import create_indexes
from app.db.client import check_db_connection
import logging
import traceback

logger = logging.getLogger(__name__)

app = FastAPI(title=settings.PROJECT_NAME)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception handler caught: {type(exc).__name__}: {str(exc)}")
    logger.error(f"Traceback: {traceback.format_exc()}")
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"}
    )

# Middlewares
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RequestValidationMiddleware)
app.add_middleware(LoggingMiddleware)

# CORS Middleware - Configure last to be the outermost middleware
# CORS Middleware - Configure last to be the outermost middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Routes
app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["auth"])
app.include_router(users.router, prefix=f"{settings.API_V1_STR}/users", tags=["users"])
app.include_router(hotels.router, prefix=f"{settings.API_V1_STR}/hotels", tags=["hotels"])
app.include_router(bookings.router, prefix=f"{settings.API_V1_STR}/bookings", tags=["bookings"])
app.include_router(search.router, prefix=f"{settings.API_V1_STR}", tags=["search"])
app.include_router(agent.router, prefix=f"{settings.API_V1_STR}/agent", tags=["agent"])

@app.on_event("startup")
async def startup_event():
    # Check MongoDB connection
    db_connected = await check_db_connection()
    if not db_connected:
        logger.warning("=" * 80)
        logger.warning("WARNING: MongoDB is not running!")
        logger.warning("Please start MongoDB to use the application:")
        logger.warning("  - Install: https://www.mongodb.com/try/download/community")
        logger.warning("  - Or use Docker: docker run -d -p 27017:27017 mongo:latest")
        logger.warning("=" * 80)
    else:
        await create_indexes()

@app.get("/")
async def root():
    return {"message": "Welcome to Hotel Booking API"}
