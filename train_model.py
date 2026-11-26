"""Train the models and save them to artifacts/.  Run:  python train_model.py"""
from src.modeling import save, train

if __name__ == "__main__":
    bundle = train()
    save(bundle)
    print(bundle["metrics"].round(3).to_string())
    print("\nBest model:", bundle["best"])
