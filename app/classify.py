"""classify.py — zero-shot blob classification via open_clip ViT-H-14 (LAION-2B).

Each SAM2 blob gets classified into one of 6 semantic labels, or deferred
to neighbor-fill if confidence is too low. OpenAI's ViT-L/14 was trained
mostly on photos and underperforms on stylized/rendered art; LAION-2B saw
more diverse content. ViT-H-14 balances quality against VRAM (~6GB).
"""
import numpy as np
import torch
import open_clip
from PIL import Image

MODEL_NAME = "ViT-H-14"
PRETRAINED = "laion2b_s32b_b79k"
DEFER_THRESHOLD = 0.20

LABEL_PROMPTS = {
    "hair": [
        "a 3D render of hair on a character",
        "hair strands, locks, or ponytail on a figure",
        "character hair, styled and colored",
    ],
    "skin": [
        "a 3D render of bare skin on a character",
        "skin tone on arms, legs, or face of a figure",
        "human skin, flesh, body surface",
    ],
    "eyes_face": [
        "a 3D render of a character's face with eyes",
        "facial features including eyes and mouth",
        "face details, eye area, expression on a figure",
    ],
    "cloth_main": [
        "a 3D render of the main clothing on a character",
        "primary outfit, dress, shirt, or pants on a figure",
        "main garment fabric on a character",
    ],
    "cloth_accent": [
        "a 3D render of decorative clothing or trim",
        "secondary garment, cape, ribbon, or bow on a figure",
        "clothing accent, decorative fabric, or accessory clothing",
    ],
    "prop": [
        "a 3D render of an accessory or prop held by a character",
        "non-clothing object, decoration, flower, or base",
        "character accessory or held item",
    ],
}
LABELS = list(LABEL_PROMPTS.keys())


class Classifier:
    def __init__(self, device=None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model, _, self.preprocess = open_clip.create_model_and_transforms(
            MODEL_NAME, pretrained=PRETRAINED, device=self.device)
        self.model.eval()
        self.tokenizer = open_clip.get_tokenizer(MODEL_NAME)
        self.text_embeds = self._encode_label_prompts()

    @torch.no_grad()
    def _encode_label_prompts(self):
        embeds = {}
        for label, prompts in LABEL_PROMPTS.items():
            tokens = self.tokenizer(prompts).to(self.device)
            feats = self.model.encode_text(tokens)
            feats = feats / feats.norm(dim=-1, keepdim=True)
            embeds[label] = feats.mean(dim=0)
            embeds[label] = embeds[label] / embeds[label].norm()
        return embeds

    @staticmethod
    def _crop_and_matte(color_img, mask, bbox):
        y0, y1, x0, x1 = bbox
        crop = color_img[y0:y1, x0:x1].copy()
        crop_mask = mask[y0:y1, x0:x1]
        mean_color = color_img[mask].mean(axis=0).astype(np.uint8)
        crop[~crop_mask] = mean_color
        return crop

    @torch.no_grad()
    def classify_blob(self, color_img, mask):
        """color_img: (H,W,3) uint8. mask: (H,W) bool.
        Returns (label_or_None, confidence). None means deferred to
        neighbor-fill (max cosine similarity below DEFER_THRESHOLD)."""
        ys, xs = np.where(mask)
        bbox = (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1)
        crop = self._crop_and_matte(color_img, mask, bbox)

        pil_img = Image.fromarray(crop).resize((224, 224))
        tensor = self.preprocess(pil_img).unsqueeze(0).to(self.device)
        image_feat = self.model.encode_image(tensor)
        image_feat = image_feat / image_feat.norm(dim=-1, keepdim=True)

        sims = {label: float(image_feat[0] @ text_feat)
                for label, text_feat in self.text_embeds.items()}
        best_label = max(sims, key=sims.get)
        best_sim = sims[best_label]

        if best_sim < DEFER_THRESHOLD:
            return None, best_sim
        return best_label, best_sim
