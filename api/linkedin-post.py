#!/usr/bin/env python3
"""
Vercel Serverless Function for LinkedIn Auto-Posting
Entry point for scheduled LinkedIn posting via Vercel Cron Jobs
"""

import sys
import os

# Add the parent directory to the path to import our main module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from linkedin_poster_optimized import handler

def main(request):
    """Vercel function entry point"""
    return handler(request)

# For Vercel compatibility
if __name__ == "__main__":
    main(None)