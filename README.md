# RecycleBin

RecycleBin is a deep learning project that classifies waste from images and provides disposal guidance based on recycling rules in Denton, Texas. The project compares three image classification models and evaluates their performance on both controlled and real-world waste images.

## Datasets

| Dataset | Images | Purpose |
|---|---:|---|
| TrashNet | 2,527 | Training, validation and evaluation |
| TACO | 209 | External real-world evaluation |

The six classification categories are cardboard, glass, metal, paper, plastic and trash.

TrashNet is divided into 1,768 training, 379 validation and 380 held-out evaluation images using stratified splitting. TACO images are selected from scenes with one annotated object and compatible category labels.

Dataset sources:
- [TrashNet](https://github.com/garythung/trashnet)
- [TACO](https://github.com/pedropro/TACO)

Follow the original dataset licenses and image attribution requirements when downloading or redistributing data.

## Models and Methodology

- **Baseline CNN:** Three convolutional blocks trained from scratch. Training was interrupted during epoch 24; the best saved checkpoint from epoch 19 was retained.
- **MobileNetV2:** ImageNet pretrained backbone with a custom classification head and fine-tuning of the last 30 layers, excluding batch normalization layers.
- **ResNet50:** ImageNet pretrained frozen backbone with a custom classification head.

Images are resized to 224 x 224 pixels. Training uses data augmentation, class weights and validation-based checkpoint selection. Each architecture includes its own input normalization.

## Results

The models are evaluated using accuracy, macro precision, macro recall, macro F1-score and confusion matrices. External evaluation uses 209 TACO photographs. Confidence threshold analysis reports both accuracy among accepted predictions and coverage. Grad-CAM visualizations illustrate regions influencing MobileNetV2 predictions.

The generated metrics and figures are stored in `results/`, including:

- `model_comparison.csv`
- `taco_model_comparison.csv`
- `confidence_analysis.csv`
- `model_performance_comparison.png`
- `gradcam_visualization.png`

## Application

The Streamlit application uses the trained MobileNetV2 model and supports image upload, camera capture, classification probability scores and manual material confirmation. It applies Denton recycling rules after the user confirms the material, item type and condition. Predictions below the initial 75% confidence threshold trigger an uncertainty warning.

## Project Structure

```text
RecycleBin/
├── app/             # Streamlit application
├── data/            # Datasets, split files and recycling rules
├── docs/            # Project documentation
├── models/          # Trained model files
├── notebooks/       # Google Colab notebooks
├── results/         # Evaluation metrics and visualizations
├── src/             # Recycling decision engine
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Execution

Create a Python environment and install dependencies from the project directory:

```bash
conda create -n recyclebin python=3.12 -y
conda activate recyclebin
python -m pip install -r requirements.txt
```

Ensure `models/mobilenetv2.keras` and `data/recycling_rules/denton.json` are available, then run:

```bash
python -m streamlit run app/app.py
```

Open http://localhost:8501 in your browser.

## Reproducing the Experiments

Open `RecycleBin.ipynb` in Google Colab for TrashNet preparation and baseline CNN training. Use `RecycleBin_TACO.ipynb` for TACO preparation, transfer learning, evaluation and explainability. The notebooks use a shared project folder in Google Drive. Enable a GPU for training and adjust the project path if necessary. The same saved dataset splits are used for all three models.

## Limitations

- Accuracy decreases on real-world images with complex backgrounds and small waste objects.
- Class imbalance and limited examples of cardboard and trash in TACO affect evaluation.
- Confidence scores are not calibrated guarantees of correctness.
- Material classification alone cannot determine the correct disposal bin. The rule engine covers a limited set of Denton recycling rules and requires user confirmation.
- Actual reductions in recycling contamination have not been measured.

## References

- [TrashNet — Thung and Yang](https://github.com/garythung/trashnet)
- [TACO — Proença and Simões](https://arxiv.org/abs/2003.06975)
- [MobileNetV2 — Sandler et al.](https://arxiv.org/abs/1801.04381)
- [ResNet — He et al.](https://arxiv.org/abs/1512.03385)
- [Grad-CAM — Selvaraju et al.](https://arxiv.org/abs/1610.02391)
- [City of Denton Recycling Program](https://www.cityofdenton.com/360/Recycling-Program)

University of North Texas | DTSC 5082 | Fall 2026
