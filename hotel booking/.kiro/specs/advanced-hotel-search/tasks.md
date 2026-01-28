# Implementation Plan

- [ ] 1. Enhance data models and database setup
- [ ] 1.1 Update Hotel model with new fields (location_coords, rating, review_count, booking_count, image_urls)
  - Modify `app/models/hotel.py` to include LocationCoordinates model and enhanced Hotel model
  - Add validation for coordinate ranges and other new fields
  - _Requirements: 1.1, 1.2, 5.1, 6.4_

- [ ] 1.2 Create RoomInventory model for availability tracking
  - Create `app/models/room_inventory.py` with RoomType enum and RoomInventory model
  - Include fields for hotel_id, room_type, date, total_rooms, available_rooms, price, max_guests
  - _Requirements: 4.1, 4.2, 4.4_

- [ ] 1.3 Create database indexes for optimized search
  - Update `app/db/indexes.py` to create text index on name/description
  - Create 2dsphere geospatial index on location_coords
  - Create compound indexes on price_per_night and rating
  - Create index on booking_count for popularity sorting
  - _Requirements: 8.1, 8.2, 8.3_

- [ ] 1.4 Create Pydantic schemas for search requests and responses
  - Create `app/schemas/search_schema.py` with SearchParams, SearchResult, LocationSuggestion models
  - Include validation for all search parameters
  - _Requirements: 1.1, 2.1, 3.1, 4.1, 5.1, 6.1, 7.1_

- [ ] 2. Implement cache service layer
- [ ] 2.1 Create cache service with Redis integration
  - Create `app/services/cache_service.py` with CacheService class
  - Implement get_search_results, set_search_results, invalidate_hotel_cache methods
  - Implement generate_cache_key method using hash of search parameters
  - _Requirements: 1.3, 9.1, 9.2, 9.3, 9.4, 9.5_

- [ ]* 2.2 Write property test for cache key uniqueness
  - **Property 15: Cache key uniqueness**
  - **Validates: Requirements 9.4**

- [ ]* 2.3 Write property test for cache TTL behavior
  - **Property 3: Search results are cached with correct TTL**
  - **Validates: Requirements 1.3**

- [ ]* 2.4 Write property test for cache invalidation
  - **Property 16: Cache invalidation on hotel update**
  - **Validates: Requirements 9.5**

- [ ] 3. Implement filter service for query building
- [ ] 3.1 Create filter service with query building logic
  - Create `app/services/filter_service.py` with FilterService class
  - Implement build_query method for location, price, amenities, rating filters
  - Implement build_sort_criteria method for different sort options
  - Handle geospatial queries with $geoNear or $near operators
  - _Requirements: 1.1, 1.2, 2.1, 2.2, 2.3, 3.1, 5.1, 6.1, 6.2, 6.3, 6.4_

- [ ]* 3.2 Write property test for price range filtering
  - **Property 5: Price range filtering is inclusive and correct**
  - **Validates: Requirements 2.1, 2.2, 2.3**

- [ ]* 3.3 Write property test for amenity filtering
  - **Property 6: Amenity filtering requires all selected amenities**
  - **Validates: Requirements 3.1**

- [ ]* 3.4 Write property test for rating filtering
  - **Property 9: Rating filtering excludes low-rated hotels**
  - **Validates: Requirements 5.1**

- [ ]* 3.5 Write property test for sorting correctness
  - **Property 11: Price sorting maintains correct order**
  - **Property 12: Rating sorting maintains correct order**
  - **Property 13: Popularity sorting maintains correct order**
  - **Validates: Requirements 6.1, 6.2, 6.3, 6.4**

- [ ] 4. Implement availability service
- [ ] 4.1 Create availability service for room inventory management
  - Create `app/services/availability_service.py` with AvailabilityService class
  - Implement check_availability method to query inventory for date ranges
  - Implement filter_available_hotels method to exclude hotels without availability
  - _Requirements: 4.1, 4.2, 4.4_

- [ ]* 4.2 Write property test for availability filtering
  - **Property 7: Availability filtering excludes unavailable hotels**
  - **Validates: Requirements 4.1, 4.2, 4.4**

- [ ]* 4.3 Write property test for availability cache TTL
  - **Property 8: Availability results are cached with correct TTL**
  - **Validates: Requirements 4.5**

- [ ] 5. Implement main search service
- [ ] 5.1 Create search service orchestrating all search operations
  - Create `app/services/search_service.py` with SearchService class
  - Implement search_hotels method integrating cache, filter, and availability services
  - Implement pagination logic with page and page_size parameters
  - Implement get_location_suggestions method for autocomplete
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 7.1, 7.2, 7.4_

- [ ]* 5.2 Write property test for location text search
  - **Property 1: Location text search returns matching hotels**
  - **Validates: Requirements 1.1**

- [ ]* 5.3 Write property test for geo-spatial search
  - **Property 2: Geo-spatial search respects radius constraint**
  - **Validates: Requirements 1.2**

- [ ]* 5.4 Write property test for autocomplete matching
  - **Property 4: Autocomplete suggestions match partial input**
  - **Validates: Requirements 1.4**

- [ ]* 5.5 Write property test for pagination correctness
  - **Property 14: Pagination returns correct subset**
  - **Validates: Requirements 7.1, 7.2, 7.4**

- [ ] 6. Create search API endpoints
- [ ] 6.1 Create search route with comprehensive query parameters
  - Create `app/api/v1/routes/search.py` with search endpoint
  - Add GET /api/v1/hotels/search endpoint with all filter parameters
  - Add GET /api/v1/hotels/locations/suggest endpoint for autocomplete
  - Integrate with SearchService and handle errors appropriately
  - _Requirements: 1.1, 1.2, 2.1, 3.1, 4.1, 5.1, 6.1, 7.1_

- [ ] 6.2 Update main.py to include search routes
  - Import and include search router in main application
  - _Requirements: 1.1_

- [ ]* 6.3 Write integration tests for search API endpoints
  - Test search endpoint with various filter combinations
  - Test autocomplete endpoint with different query lengths
  - Test error handling for invalid parameters
  - _Requirements: 1.1, 1.4, 2.1, 3.1, 4.1, 5.1, 6.1, 7.1_

- [ ] 7. Checkpoint - Ensure all backend tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 8. Create frontend search bar component
- [ ] 8.1 Create SearchBar component with location autocomplete
  - Create `src/components/SearchBar.jsx` with input fields for location, dates, guests
  - Implement autocomplete using debounced API calls (300ms)
  - Add date pickers for check-in and check-out with validation
  - Add guest count selector
  - _Requirements: 10.1, 10.2_

- [ ]* 8.2 Write property test for autocomplete trigger
  - **Property 17: Autocomplete triggers after minimum characters**
  - **Validates: Requirements 10.2**

- [ ]* 8.3 Write unit tests for SearchBar component
  - Test input validation
  - Test date range validation (check-out after check-in)
  - Test autocomplete debouncing
  - _Requirements: 10.1, 10.2_

- [ ] 9. Create frontend filter panel component
- [ ] 9.1 Create FilterPanel component with all filter controls
  - Create `src/components/FilterPanel.jsx` with collapsible sections
  - Implement price range slider with dynamic min/max values
  - Implement amenity checkboxes (WiFi, Pool, Parking, Gym, Restaurant, Pet-Friendly)
  - Implement rating filter with star icons
  - Debounce filter changes (500ms) before triggering search
  - _Requirements: 2.4, 3.2, 5.2, 10.3_

- [ ]* 9.2 Write unit tests for FilterPanel component
  - Test filter state management
  - Test debouncing behavior
  - Test collapsible sections
  - _Requirements: 2.4, 3.2, 5.2, 10.3_

- [ ] 10. Create active filters display component
- [ ] 10.1 Create ActiveFilters component showing removable filter tags
  - Create `src/components/ActiveFilters.jsx` displaying active filters as tags
  - Implement individual filter removal
  - Implement "Clear All" functionality
  - _Requirements: 10.4_

- [ ]* 10.2 Write property test for active filter display
  - **Property 18: Active filters display correctly**
  - **Validates: Requirements 10.4**

- [ ] 11. Create sort dropdown component
- [ ] 11.1 Create SortDropdown component with sorting options
  - Create `src/components/SortDropdown.jsx` with dropdown menu
  - Add options: Price (Low to High), Price (High to Low), Rating, Popularity
  - Persist sort selection when filters change
  - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

- [ ]* 11.2 Write unit tests for SortDropdown component
  - Test sort option selection
  - Test persistence across filter changes
  - _Requirements: 6.1, 6.5_

- [ ] 12. Create hotel results grid component
- [ ] 12.1 Create HotelResultsGrid component with pagination
  - Create `src/components/HotelResultsGrid.jsx` displaying hotel cards in grid
  - Implement pagination controls with page numbers
  - Show loading state during API calls
  - Show empty state with helpful message when no results
  - Display total result count
  - _Requirements: 7.3, 7.5, 10.5_

- [ ]* 12.2 Write unit tests for HotelResultsGrid component
  - Test pagination controls
  - Test loading state display
  - Test empty state display
  - _Requirements: 7.3, 10.5_

- [ ] 13. Create enhanced hotel card component
- [ ] 13.1 Create HotelCard component with rich information display
  - Create `src/components/HotelCard.jsx` displaying hotel image, name, location, price, rating, amenities
  - Show star rating with review count
  - Show amenity icons
  - Add "Book Now" button
  - Implement lazy loading for images
  - _Requirements: 5.3_

- [ ]* 13.2 Write unit tests for HotelCard component
  - Test data display
  - Test image lazy loading
  - Test click handlers
  - _Requirements: 5.3_

- [ ] 14. Update HotelList page with new search functionality
- [ ] 14.1 Refactor HotelList page to integrate all search components
  - Update `src/pages/HotelList.jsx` to use SearchBar, FilterPanel, ActiveFilters, SortDropdown, HotelResultsGrid
  - Implement search state management using React hooks or React Query
  - Integrate with search API endpoint
  - Handle URL query parameters for shareable search links
  - Maintain filter and sort state during pagination
  - _Requirements: 1.1, 2.5, 6.5, 7.5_

- [ ]* 14.2 Write integration tests for HotelList page
  - Test complete search flow
  - Test filter application and removal
  - Test sorting and pagination together
  - Test URL parameter handling
  - _Requirements: 1.1, 2.5, 6.5, 7.5_

- [ ] 15. Update Home page with prominent search bar
- [ ] 15.1 Enhance Home page with search functionality
  - Update `src/pages/Home.jsx` to include SearchBar component
  - Add popular destinations section
  - Implement search submission that navigates to HotelList with parameters
  - _Requirements: 10.1_

- [ ]* 15.2 Write unit tests for Home page
  - Test search submission
  - Test navigation with search parameters
  - _Requirements: 10.1_

- [ ] 16. Create API service methods for search
- [ ] 16.1 Add search methods to API service
  - Update `src/services/api.js` to add searchHotels method
  - Add getLocationSuggestions method for autocomplete
  - Implement request cancellation for pending searches
  - _Requirements: 1.1, 1.4_

- [ ]* 16.2 Write unit tests for API service methods
  - Test request formatting
  - Test request cancellation
  - Test error handling
  - _Requirements: 1.1, 1.4_

- [ ] 17. Implement error handling and loading states
- [ ] 17.1 Add comprehensive error handling across frontend
  - Implement error boundary component for graceful error handling
  - Add toast notifications for API errors
  - Implement retry logic for failed requests
  - Add timeout handling with user feedback
  - _Requirements: 10.5_

- [ ]* 17.2 Write unit tests for error handling
  - Test error boundary behavior
  - Test retry logic
  - Test timeout handling
  - _Requirements: 10.5_

- [ ] 18. Add data migration script for existing hotels
- [ ] 18.1 Create migration script to update existing hotel documents
  - Create `hotel-booking-backend/scripts/migrate_hotels.py` to add new fields
  - Add default location_coords based on location string (use geocoding API or manual mapping)
  - Add default rating, review_count, booking_count values
  - Add empty image_urls array
  - _Requirements: 1.1, 1.2, 5.1, 6.4_

- [ ] 18.2 Create script to populate sample room inventory data
  - Create `hotel-booking-backend/scripts/populate_inventory.py` to add room inventory
  - Generate inventory for next 90 days for each hotel
  - Add multiple room types per hotel
  - _Requirements: 4.1_

- [ ] 19. Final checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 20. Update documentation
- [ ] 20.1 Update README with search feature documentation
  - Document new API endpoints with examples
  - Document search parameters and filter options
  - Add setup instructions for indexes and cache
  - _Requirements: 1.1_

- [ ] 20.2 Add API documentation with examples
  - Create example requests and responses for search endpoint
  - Document error responses
  - Add rate limiting information
  - _Requirements: 1.1_
