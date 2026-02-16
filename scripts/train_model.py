"""Train the symptom classifier. Run from project root: python scripts/train_model.py"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

if __name__ == "__main__":
    from ml.train_model import main
    main()
