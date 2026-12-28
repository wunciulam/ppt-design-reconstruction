#!/usr/bin/env python3
"""Find color candidates in selected source slide images (requires Pillow).
Semantic assignment and review remain the agent/designer's responsibility.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

def candidates(paths,limit=18):
    from PIL import Image
    bins={}
    for path in paths:
        with Image.open(path) as original:
            rgb=original.convert("RGBA")
            rgb.thumbnail((800,800),Image.Resampling.NEAREST)
            for r,g,b,a in rgb.getdata():
                if a < 240:
                    continue
                key=(r//16,g//16,b//16)
                bucket=bins.setdefault(key,Counter())
                bucket[(r,g,b)]+=1
    total=sum(sum(v.values()) for v in bins.values())
    result=[]
    for key,bucket in sorted(bins.items(),key=lambda p:-sum(p[1].values()))[:limit]:
        # Select an observed pixel, never invent a quantized approximated color.
        color,_=bucket.most_common(1)[0]
        result.append({"rgb":"".join(f"{v:02X}" for v in color),"coverage_percent":round(100*sum(bucket.values())/max(1,total),3)})
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("images",nargs="+",type=Path)
    p.add_argument("--limit",type=int,default=24)
    a=p.parse_args()
    if not 1<=a.limit<=128:
        p.error("limit must be 1–128")
    print(json.dumps({"candidates":candidates(a.images,a.limit),"note":"Pixel frequency only: map to semantic roles using visual context. Photos, shadows and gradients can dominate; sample flat UI/text areas separately."},ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
