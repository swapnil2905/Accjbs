# AI Coding Agent Instructions for JobSpy

JobSpy is a concurrent job scraping library that aggregates listings from multiple job boards. These instructions will help you understand the codebase architecture and development patterns.

## Project Architecture

- **Core Module (`jobspy/__init__.py`)**: Entry point containing the main `scrape_jobs()` function that orchestrates concurrent scraping
- **Site-Specific Modules**: Each job board has its own module (e.g. `linkedin/`, `indeed/`) with:
  - `__init__.py`: Scraper class implementation
  - `constant.py`: Site-specific constants and URL patterns
  - `util.py`: Helper functions for that site

## Key Abstractions

1. **Scraper Classes**: Each site scraper inherits from the base model patterns in `model.py`:
   - `JobType`: Enum mapping job types across different languages
   - `ScraperInput`: Common input parameters for all scrapers
   - `JobResponse`: Standardized job listing output format

2. **Data Flow**:
   ```python
   scrape_jobs() -> ThreadPoolExecutor -> Site Scrapers -> JobResponse -> DataFrame
   ```

## Development Patterns

1. **Adding New Job Boards**:
   - Create new directory under `jobspy/` with the required files
   - Implement scraper class following existing patterns (see `linkedin/` for reference)
   - Add scraper to the `SCRAPER_MAPPING` in `__init__.py`

2. **Error Handling**:
   - Use custom exceptions from `exception.py`
   - Handle site-specific errors in scraper classes
   - Implement proxy rotation if provided

3. **Data Processing**:
   - Use `util.extract_salary()` for consistent salary parsing
   - Convert all salaries to annual using `util.convert_to_annual()`
   - Follow `desired_order` from `util.py` for DataFrame columns

## Testing & Development

- Project uses Poetry for dependency management
- Python 3.10+ required
- Format code using Black (line length 88)
- Run tests using pytest (once added)

## Common Tasks

1. **Running Local Development**:
   ```bash
   poetry install
   poetry shell
   python demo.py
   ```

2. **Debugging Scraper Issues**:
   - Enable verbose logging in `scrape_jobs(verbose=1)`
   - Check proxy rotation with `proxies` parameter
   - Use `description_format="html"` to preserve raw job descriptions

## Integration Points

1. **External Dependencies**:
   - `requests`/`tls-client` for HTTP requests
   - `beautifulsoup4` for HTML parsing
   - `pandas` for data aggregation
   - `markdownify` for description formatting

2. **Rate Limiting**:
   - Implement delays in site-specific scrapers
   - Use proxy rotation for high-volume scraping
   - Follow each site's terms of service