#!/usr/bin/env python3
"""Portable wrapper around the unchanged frozen group AP evaluator.

RELEASE UTILITY ONLY: not the historical paper evaluation entrypoint.
Does not load images, YOLO, or perform inference; operates on supplied JSON.
Input GT JSON list: [{"image_id":"a", "cls":0, "box":[x1,y1,x2,y2], "group":"G1"}, ...]
Input detection JSON list: [{"image_id":"a", "cls":0, "box":[x1,y1,x2,y2], "conf":0.9}, ...]
"""
import argparse
import json
from pathlib import Path
from group_ap_evaluator import GT, Det, evaluate_group_ap

THRS=[round(0.50+0.05*i,2) for i in range(10)]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--gt-json',type=Path,required=True)
    p.add_argument('--det-json',type=Path,required=True)
    p.add_argument('--group',choices=['G1','G2','G3'],default='G1')
    p.add_argument('--classes',type=int,nargs='+',required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    gts=[GT(**x) for x in json.loads(a.gt_json.read_text(encoding='utf-8'))]
    dets=[Det(**x) for x in json.loads(a.det_json.read_text(encoding='utf-8'))]
    output=evaluate_group_ap(gts,dets,a.group,a.classes,THRS)
    result={'target_group':a.group,'classes':a.classes,'ap_by_iou':{
        str(thr):{'mean_ap':res['mean_ap'],'n_defined_classes':res['n_defined_classes']}
        for thr,res in output.items()
    }}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('Saved',a.output)

if __name__=='__main__':
    main()
