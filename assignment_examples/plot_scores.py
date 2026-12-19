"""Create a bar chart from a CSV with name,score columns; excludes invalid scores."""
import argparse,csv

def main():
    p=argparse.ArgumentParser(); p.add_argument("csv_path"); p.add_argument("--output",default="scores.png"); a=p.parse_args()
    names=[]; scores=[]; excluded=0
    with open(a.csv_path,newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        if not {"name","score"}.issubset(reader.fieldnames or []): raise ValueError("Need name,score columns")
        for row in reader:
            try:
                score=float(row["score"])
                if not row["name"].strip() or not 0<=score<=100: raise ValueError
                names.append(row["name"].strip()); scores.append(score)
            except (ValueError,TypeError): excluded+=1
    if not scores: raise ValueError("No valid scores to plot")
    import matplotlib.pyplot as plt
    plt.figure(figsize=(9,5)); plt.bar(names,scores); plt.title("Student Scores")
    plt.xlabel("Student"); plt.ylabel("Score"); plt.ylim(0,100); plt.xticks(rotation=30,ha="right")
    plt.tight_layout(); plt.savefig(a.output,dpi=160)
    print({"valid":len(scores),"excluded":excluded,"average":sum(scores)/len(scores),"chart":a.output})
if __name__=="__main__": main()
