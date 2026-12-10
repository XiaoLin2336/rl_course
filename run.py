import os, yaml
with open("config.yaml", encoding="utf-8") as f:
    cfg = yaml.safe_load(f)
out = cfg["output_dir"]
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "config_used.txt"), "w", encoding="utf-8") as f:
    f.write(f"env={cfg['env_name']}\nseed={cfg['seed']}\nsteps={cfg['train_steps']}\noutput={out}\n")
print("生效配置:", cfg)