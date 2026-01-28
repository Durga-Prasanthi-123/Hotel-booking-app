# Design Document: Advanced Hotel Search & Filtering System

## Overview

This design document outlines the architecture and implementation strategy for an advanced hotel search and filtering system. The system provides a comprehensive search experience with location-based queries, multi-criteria filtering, real-time availability checking, and intelligent caching. The solution integrates with the existing FastAPI backend and React frontend, enhancing the current basic hotel listing with production-grade search capabilities.

The system is designed to handle high traffic through Redis caching, optimize database queries through strategic indexing, and provide a responsive user experience through efficient API design and frontend state management.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Search Bar   │  │ Filter Panel │  │ Results Grid │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ HTTP/REST
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   Backend (FastAPI)                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Search API   │  │ Filter Engine│  │ Cache Service│      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
    ┌──────────────────┐        ┌──────────────────┐
    │   MongoDB        │        │   Redis Cache    │
    │  - Hotels        │        │  - Search Results│
    │  - Inventory     │        │  - Hotel Data    │
    └──────────────────┘        └──────────────────┘
```

### Component Interaction Flow

1. **User Input**: User enters search criteria in the frontend
2. **API Request**: Frontend sends search request with filters to backend
3. **Cache Check**: Backend checks Redis for cached results
4. **Database Query**: If cache miss, execute optimized MongoDB query
5. **Result Processing**: Apply filters, sorting, and pagination
6. **Cache Storage**: Store results in Redis with TTL
7. **Response**: Return formatted results to frontend
8. **UI Update**: Frontend renders results with applied filters

## Components and Interfaces

### Backend Components

#### 1. Search Service (`app/services/search_service.py`)

Primary service handling all search operations.

```python
class SearchService:
    async def search_hotels(
        self,
        location: Optional[str] = None,
        coordinates: Optional[Tuple[float, float]] = None,
        radius_km: float = 50,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        amenities: Optional[List[str]] = None,
        min_rating: Optional[float] = None,
        check_in: Optional[date] = None,
        check_out: Optional[date] = None,
        guests: int = 1,
        sort_by: str = "price_asc",
        page: int = 1,
        page_size: int = 20
    ) -> SearchResult
    
    async def get_location_suggestions(
        self,
        query: str,
        limit: int = 10
    ) -> List[LocationSuggestion]
```

#### 2. Filter Engine (`app/services/filter_service.py`)

Handles building MongoDB queries based on filter criteria.

```python
class FilterService:
    def build_query(
        self,
        location: Optional[str],
        coordinates: Optional[Tuple[float, float]],
        radius_km: float,
        min_price: Optional[float],
        max_price: Optional[float],
        amenities: Optional[List[str]],
        min_rating: Optional[float]
    ) -> Dict
    
    def build_sort_criteria(self, sort_by: str) -> List[Tuple[str, int]]
```

#### 3. Availability Service (`app/services/availability_service.py`)

Manages room inventory and availability checking.

```python
class AvailabilityService:
    async def check_availability(
        self,
        hotel_id: str,
        check_in: date,
        check_out: date,
        guests: int
    ) -> AvailabilityResult
    
    async def filter_available_hotels(
        self,
        hotel_ids: List[str],
        check_in: date,
        check_out: date,
        guests: int
    ) -> List[str]
```

#### 4. Cache Service (`app/services/cache_service.py`)

Manages Redis caching for search results and hotel data.

```python
class CacheService:
    async def get_search_results(self, cache_key: str) -> Optional[Dict]
    
    async def set_search_results(
        self,
        cache_key: str,
        data: Dict,
        ttl: int = 300
    ) -> None
    
    async def invalidate_hotel_cache(self, hotel_id: str) -> None
    
    def generate_cache_key(self, **params) -> str
```

#### 5. Index Manager (`app/db/indexes.py`)

Manages MongoDB index creation and maintenance.

```python
async def create_search_indexes():
    # Text index for name and description
    await db.hotels.create_index([
        ("name", "text"),
        ("description", "text")
    ])
    
    # Geospatial index for location
    await db.hotels.create_index([("location_coords", "2dsphere")])
    
    # Compound indexes for filtering
    await db.hotels.create_index([
        ("price_per_night", 1),
        ("rating", -1)
    ])
```

### Frontend Components

#### 1. SearchBar Component (`src/components/SearchBar.jsx`)

Main search input with autocomplete.

```javascript
interface SearchBarProps {
    onSearch: (params: SearchParams) => void;
    initialValues?: SearchParams;
}

const SearchBar: React.FC<SearchBarProps> = ({ onSearch, initialValues })
```

#### 2. FilterPanel Component (`src/components/FilterPanel.jsx`)

Sidebar with all filter controls.

```javascript
interface FilterPanelProps {
    filters: FilterState;
    onFilterChange: (filters: FilterState) => void;
    priceRange: { min: number; max: number };
}

const FilterPanel: React.FC<FilterPanelProps> = ({ filters, onFilterChange, priceRange })
```

#### 3. HotelResultsGrid Component (`src/components/HotelResultsGrid.jsx`)

Displays paginated search results.

```javascript
interface HotelResultsGridProps {
    hotels: Hotel[];
    loading: boolean;
    totalCount: number;
    currentPage: number;
    onPageChange: (page: number) => void;
    onHotelClick: (hotel: Hotel) => void;
}

const HotelResultsGrid: React.FC<HotelResultsGridProps> = (props)
```

#### 4. SortDropdown Component (`src/components/SortDropdown.jsx`)

Sorting options selector.

```javascript
interface SortDropdownProps {
    value: string;
    onChange: (sortBy: string) => void;
}

const SortDropdown: React.FC<SortDropdownProps> = ({ value, onChange })
```

#### 5. ActiveFilters Component (`src/components/ActiveFilters.jsx`)

Displays and manages active filter tags.

```javascript
interface ActiveFiltersProps {
    filters: FilterState;
    onRemoveFilter: (filterKey: string) => void;
    onClearAll: () => void;
}

const ActiveFilters: React.FC<ActiveFiltersProps> = (props)
```

### API Endpoints

#### Search Endpoint

```
GET /api/v1/hotels/search

Query Parameters:
- location: string (optional)
- lat: float (optional)
- lng: float (optional)
- radius_km: float (default: 50)
- min_price: float (optional)
- max_price: float (optional)
- amenities: string[] (optional, comma-separated)
- min_rating: float (optional)
- check_in: date (optional, ISO format)
- check_out: date (optional, ISO format)
- guests: int (default: 1)
- sort_by: string (default: "price_asc")
  Options: price_asc, price_desc, rating_desc, popularity_desc
- page: int (default: 1)
- page_size: int (default: 20)

Response:
{
    "hotels": [
        {
            "id": "string",
            "name": "string",
            "description": "string",
            "location": "string",
            "location_coords": {"lat": float, "lng": float},
            "price_per_night": float,
            "amenities": ["string"],
            "rating": float,
            "review_count": int,
            "image_url": "string",
            "available_rooms": int
        }
    ],
    "total_count": int,
    "page": int,
    "page_size": int,
    "total_pages": int,
    "filters_applied": {
        "location": "string",
        "price_range": {"min": float, "max": float},
        "amenities": ["string"],
        "min_rating": float,
        "dates": {"check_in": "date", "check_out": "date"}
    }
}
```

#### Location Autocomplete Endpoint

```
GET /api/v1/hotels/locations/suggest

Query Parameters:
- q: string (required, minimum 2 characters)
- limit: int (default: 10)

Response:
{
    "suggestions": [
        {
            "city": "string",
            "country": "string",
            "hotel_count": int
        }
    ]
}
```

## Data Models

### Enhanced Hotel Model

```python
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class LocationCoordinates(BaseModel):
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)

class Hotel(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    name: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=10, max_length=2000)
    location: str  # City name
    location_coords: LocationCoordinates  # For geo queries
    price_per_night: float = Field(..., gt=0)
    amenities: List[str] = []
    rating: float = Field(default=0.0, ge=0, le=5)
    review_count: int = Field(default=0, ge=0)
    booking_count: int = Field(default=0, ge=0)  # For popularity sorting
    image_url: Optional[str] = None
    image_urls: List[str] = []  # Multiple images
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
```

### Room Inventory Model

```python
class RoomType(str, Enum):
    STANDARD = "standard"
    DELUXE = "deluxe"
    SUITE = "suite"
    PRESIDENTIAL = "presidential"

class RoomInventory(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    hotel_id: str
    room_type: RoomType
    date: date
    total_rooms: int = Field(..., ge=0)
    available_rooms: int = Field(..., ge=0)
    price: float = Field(..., gt=0)
    max_guests: int = Field(default=2, ge=1)
    
    class Config:
        populate_by_name = True
```

### Search Result Model

```python
class SearchResult(BaseModel):
    hotels: List[Hotel]
    total_count: int
    page: int
    page_size: int
    total_pages: int
    filters_applied: Dict[str, Any]
```

### Filter State (Frontend)

```typescript
interface FilterState {
    location: string;
    coordinates?: { lat: number; lng: number };
    priceRange: { min: number; max: number };
    amenities: string[];
    minRating: number;
    checkIn?: Date;
    checkOut?: Date;
    guests: number;
    sortBy: string;
}
```

## Correctness Properties


*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Location text search returns matching hotels

*For any* city name and hotel dataset, when searching by location, all returned hotels should have a location field that matches the search query.

**Validates: Requirements 1.1**

### Property 2: Geo-spatial search respects radius constraint

*For any* geographic coordinates and radius, all returned hotels should be within the specified distance from the search coordinates.

**Validates: Requirements 1.2**

### Property 3: Search results are cached with correct TTL

*For any* search query, executing the same query twice within 5 minutes should return cached results without hitting the database, and after 5 minutes should query the database again.

**Validates: Requirements 1.3**

### Property 4: Autocomplete suggestions match partial input

*For any* partial city name (2+ characters), all autocomplete suggestions should contain the input string as a substring (case-insensitive).

**Validates: Requirements 1.4**

### Property 5: Price range filtering is inclusive and correct

*For any* minimum and maximum price values, all returned hotels should have prices greater than or equal to the minimum and less than or equal to the maximum.

**Validates: Requirements 2.1, 2.2, 2.3**

### Property 6: Amenity filtering requires all selected amenities

*For any* set of selected amenities, all returned hotels should contain every amenity in the selected set.

**Validates: Requirements 3.1**

### Property 7: Availability filtering excludes unavailable hotels

*For any* check-in and check-out date range, all returned hotels should have at least one room type with available inventory for every date in the range.

**Validates: Requirements 4.1, 4.2, 4.4**

### Property 8: Availability results are cached with correct TTL

*For any* availability query, executing the same query twice within 2 minutes should return cached results, and after 2 minutes should query the database again.

**Validates: Requirements 4.5**

### Property 9: Rating filtering excludes low-rated hotels

*For any* minimum rating threshold, all returned hotels should have ratings greater than or equal to that threshold.

**Validates: Requirements 5.1**

### Property 10: Rating calculation is accurate

*For any* hotel with reviews, the calculated average rating should equal the sum of all review ratings divided by the number of reviews.

**Validates: Requirements 5.4**

### Property 11: Price sorting maintains correct order

*For any* search results sorted by price ascending, each hotel's price should be less than or equal to the next hotel's price. For descending, each price should be greater than or equal to the next.

**Validates: Requirements 6.1, 6.2**

### Property 12: Rating sorting maintains correct order

*For any* search results sorted by rating, each hotel's rating should be greater than or equal to the next hotel's rating.

**Validates: Requirements 6.3**

### Property 13: Popularity sorting maintains correct order

*For any* search results sorted by popularity, each hotel's booking count should be greater than or equal to the next hotel's booking count.

**Validates: Requirements 6.4**

### Property 14: Pagination returns correct subset

*For any* search results and page number, the returned hotels should be the correct subset based on page size, and the total count should match the actual number of matching hotels.

**Validates: Requirements 7.1, 7.2, 7.4**

### Property 15: Cache key uniqueness

*For any* two different sets of search parameters, the generated cache keys should be different, ensuring that different searches don't return incorrect cached results.

**Validates: Requirements 9.4**

### Property 16: Cache invalidation on hotel update

*For any* hotel update, all cache entries containing that hotel should be invalidated, ensuring users see fresh data.

**Validates: Requirements 9.5**

### Property 17: Autocomplete triggers after minimum characters

*For any* location input, autocomplete suggestions should only appear after typing at least 2 characters.

**Validates: Requirements 10.2**

### Property 18: Active filters display correctly

*For any* set of applied filters, the UI should display a removable tag for each active filter, and removing a tag should remove that filter from the search.

**Validates: Requirements 10.4**

## Error Handling

### Backend Error Scenarios

1. **Invalid Search Parameters**
   - Validation: Use Pydantic schemas to validate all input parameters
   - Response: 400 Bad Request with detailed error messages
   - Example: Invalid date format, negative prices, invalid coordinates

2. **Database Connection Failures**
   - Handling: Implement retry logic with exponential backoff
   - Response: 503 Service Unavailable
   - Logging: Log all database errors with context

3. **Redis Cache Unavailable**
   - Handling: Gracefully degrade to direct database queries
   - Response: Continue serving requests without caching
   - Logging: Alert on cache failures

4. **Geospatial Query Errors**
   - Validation: Ensure coordinates are within valid ranges (-90 to 90 lat, -180 to 180 lng)
   - Response: 400 Bad Request with specific error message
   - Fallback: Fall back to text-based location search

5. **Timeout Errors**
   - Configuration: Set reasonable timeouts for database queries (5s) and cache operations (1s)
   - Response: 504 Gateway Timeout
   - Logging: Log slow queries for optimization

### Frontend Error Scenarios

1. **API Request Failures**
   - Handling: Display user-friendly error messages
   - Retry: Implement automatic retry for network errors
   - Fallback: Show cached results if available

2. **Invalid User Input**
   - Validation: Client-side validation before API calls
   - Feedback: Real-time validation messages
   - Prevention: Disable invalid date ranges (check-out before check-in)

3. **Empty Search Results**
   - Handling: Display helpful message suggesting to broaden search criteria
   - Suggestions: Show popular destinations or recent searches

4. **Slow Network**
   - Handling: Show loading indicators
   - Timeout: Set reasonable timeout (30s) before showing error
   - Feedback: Allow users to cancel long-running requests

## Testing Strategy

### Unit Testing

The testing strategy employs both unit tests and property-based tests to ensure comprehensive coverage.

**Backend Unit Tests:**

1. **Filter Service Tests**
   - Test query building for each filter type
   - Test compound filter combinations
   - Test edge cases (empty filters, extreme values)

2. **Cache Service Tests**
   - Test cache key generation
   - Test cache hit/miss scenarios
   - Test TTL expiration
   - Test cache invalidation

3. **Availability Service Tests**
   - Test date range calculations
   - Test inventory queries
   - Test edge cases (same-day bookings, long stays)

**Frontend Unit Tests:**

1. **Component Tests**
   - Test SearchBar input handling and validation
   - Test FilterPanel state management
   - Test HotelResultsGrid rendering
   - Test pagination controls

2. **Integration Tests**
   - Test search flow from input to results
   - Test filter application and removal
   - Test sorting and pagination together

### Property-Based Testing

Property-based testing will be implemented using **Hypothesis** for Python backend tests and **fast-check** for TypeScript/JavaScript frontend tests. Each property-based test should run a minimum of 100 iterations to ensure thorough coverage.

**Backend Property Tests:**

Each property-based test must be tagged with a comment explicitly referencing the correctness property from this design document using the format: `# Feature: advanced-hotel-search, Property {number}: {property_text}`

1. **Property 1 Test: Location text search**
   - Generate: Random city names and hotel datasets
   - Test: All returned hotels match the search location
   - Tag: `# Feature: advanced-hotel-search, Property 1: Location text search returns matching hotels`

2. **Property 2 Test: Geo-spatial radius**
   - Generate: Random coordinates, radii, and hotel locations
   - Test: All returned hotels are within the specified radius
   - Tag: `# Feature: advanced-hotel-search, Property 2: Geo-spatial search respects radius constraint`

3. **Property 3 Test: Search cache TTL**
   - Generate: Random search parameters
   - Test: Cache behavior before and after TTL expiration
   - Tag: `# Feature: advanced-hotel-search, Property 3: Search results are cached with correct TTL`

4. **Property 5 Test: Price range filtering**
   - Generate: Random price ranges and hotel datasets
   - Test: All returned hotels fall within the price range
   - Tag: `# Feature: advanced-hotel-search, Property 5: Price range filtering is inclusive and correct`

5. **Property 6 Test: Amenity filtering**
   - Generate: Random amenity combinations and hotel datasets
   - Test: All returned hotels have all selected amenities
   - Tag: `# Feature: advanced-hotel-search, Property 6: Amenity filtering requires all selected amenities`

6. **Property 7 Test: Availability filtering**
   - Generate: Random date ranges and inventory data
   - Test: All returned hotels have availability for the full date range
   - Tag: `# Feature: advanced-hotel-search, Property 7: Availability filtering excludes unavailable hotels`

7. **Property 11 Test: Price sorting**
   - Generate: Random hotel datasets
   - Test: Results are correctly ordered by price
   - Tag: `# Feature: advanced-hotel-search, Property 11: Price sorting maintains correct order`

8. **Property 14 Test: Pagination correctness**
   - Generate: Random result sets and page numbers
   - Test: Correct subset is returned for each page
   - Tag: `# Feature: advanced-hotel-search, Property 14: Pagination returns correct subset`

9. **Property 15 Test: Cache key uniqueness**
   - Generate: Random search parameter combinations
   - Test: Different parameters produce different cache keys
   - Tag: `# Feature: advanced-hotel-search, Property 15: Cache key uniqueness`

**Frontend Property Tests:**

1. **Property 17 Test: Autocomplete trigger**
   - Generate: Random input strings of varying lengths
   - Test: Autocomplete only triggers after 2+ characters
   - Tag: `// Feature: advanced-hotel-search, Property 17: Autocomplete triggers after minimum characters`

2. **Property 18 Test: Active filter display**
   - Generate: Random filter combinations
   - Test: UI displays correct number of filter tags
   - Tag: `// Feature: advanced-hotel-search, Property 18: Active filters display correctly`

### Test Configuration

- **Hypothesis Configuration**: Set minimum 100 examples per test
- **fast-check Configuration**: Set minimum 100 runs per test
- **Test Isolation**: Each test should set up and tear down its own data
- **Mocking**: Minimize mocking; prefer testing against real Redis and MongoDB test instances
- **CI Integration**: All tests must pass before merging

## Performance Considerations

### Database Optimization

1. **Indexing Strategy**
   - Text indexes for search queries
   - Geospatial indexes for location queries
   - Compound indexes for common filter combinations
   - Regular index maintenance and analysis

2. **Query Optimization**
   - Use projection to limit returned fields
   - Implement query result limits
   - Use aggregation pipelines for complex queries
   - Monitor and optimize slow queries

### Caching Strategy

1. **Cache Layers**
   - L1: Search results (5-minute TTL)
   - L2: Hotel details (15-minute TTL)
   - L3: Availability data (2-minute TTL)

2. **Cache Invalidation**
   - Invalidate on hotel updates
   - Invalidate on booking creation
   - Use cache tags for bulk invalidation

3. **Cache Warming**
   - Pre-cache popular searches
   - Pre-cache featured hotels
   - Background job for cache warming

### Frontend Optimization

1. **API Request Optimization**
   - Debounce search input (300ms)
   - Debounce filter changes (500ms)
   - Cancel pending requests on new search

2. **Rendering Optimization**
   - Virtual scrolling for large result sets
   - Lazy loading for images
   - Memoization for expensive computations

3. **State Management**
   - Use React Query for server state
   - Implement optimistic updates
   - Cache API responses client-side

## Security Considerations

1. **Input Validation**
   - Sanitize all user inputs
   - Validate data types and ranges
   - Prevent NoSQL injection

2. **Rate Limiting**
   - Limit search requests per user (10/minute)
   - Limit autocomplete requests (20/minute)
   - Use Redis for distributed rate limiting

3. **Data Exposure**
   - Only return necessary hotel data
   - Implement field-level permissions
   - Sanitize error messages

## Deployment Considerations

1. **Database Migration**
   - Create indexes before deploying
   - Test index performance on production-like data
   - Plan for zero-downtime index creation

2. **Cache Warming**
   - Warm cache before switching traffic
   - Monitor cache hit rates
   - Alert on cache failures

3. **Monitoring**
   - Track search query performance
   - Monitor cache hit rates
   - Alert on error rate increases
   - Track user engagement metrics

## Future Enhancements

1. **Advanced Features**
   - Fuzzy location matching
   - Natural language search
   - Personalized search results
   - Search history and saved searches

2. **Performance**
   - Elasticsearch integration for advanced search
   - CDN caching for static hotel data
   - GraphQL for flexible data fetching

3. **Analytics**
   - Search analytics dashboard
   - A/B testing for search relevance
   - User behavior tracking
