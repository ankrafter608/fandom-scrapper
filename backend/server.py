from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
import asyncio
from fandom_scraper.core import FandomScraper
from fandom_scraper.models import WikiPage

app = FastAPI(title="Fandom Perfection API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ScrapeRequest(BaseModel):
    wiki: str
    limit: Optional[int] = None
    format: str = "json"

class JobStatus(BaseModel):
    id: str
    status: str
    progress: int
    total: int
    message: str

jobs = {}

async def run_dump_job(job_id: str, wiki: str, limit: Optional[int]):
    jobs[job_id] = {"status": "searching", "progress": 0, "total": 0, "message": "Discovering pages..."}
    try:
        scraper = FandomScraper(wiki)
        titles = await scraper.get_all_page_titles()
        if limit:
            titles = titles[:limit]
        
        total = len(titles)
        jobs[job_id]["total"] = total
        jobs[job_id]["status"] = "scraping"
        
        output_dir = f"dumps/{wiki}"
        os.makedirs(output_dir, exist_ok=True)
        
        # Concurrency control - your Ryzen 7500f can handle a lot, 
        # but the bottleneck is Fandom's server limits. 15 is a safe but fast number.
        sem = asyncio.Semaphore(15)
        processed_count = 0

        async def worker(title: str):
            nonlocal processed_count
            async with sem:
                page = await scraper.get_page_info(title)
                if page:
                    filename = "".join(x for x in title if x.isalnum() or x in " -_").strip()
                    path = os.path.join(output_dir, f"{filename}.json")
                    import json
                    with open(path, "w", encoding="utf-8") as f:
                        json.dump(page.model_dump(), f, indent=4, ensure_ascii=False)
                
                processed_count += 1
                jobs[job_id]["progress"] = processed_count
                jobs[job_id]["message"] = f"Scraped {title}"

        # Create all tasks and run them concurrently
        tasks = [worker(title) for title in titles]
        await asyncio.gather(*tasks)
            
        jobs[job_id]["status"] = "completed"
        jobs[job_id]["message"] = "Finished successfully"
        await scraper.close()
    except Exception as e:
        jobs[job_id]["status"] = "failed"
        jobs[job_id]["message"] = str(e)

@app.post("/scrape")
async def start_scrape(req: ScrapeRequest, background_tasks: BackgroundTasks):
    job_id = f"{req.wiki}_{int(asyncio.get_event_loop().time())}"
    background_tasks.add_task(run_dump_job, job_id, req.wiki, req.limit)
    return {"job_id": job_id}

@app.get("/status/{job_id}")
async def get_status(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return jobs[job_id]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=1337)
