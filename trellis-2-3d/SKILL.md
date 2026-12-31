---
name: trellis-2-3d
description: >-
  TRELLIS.2 (Microsoft) — генерация 3D-модели из одного фото с PBR-текстурами.
  Используй, когда нужно из фото получить текстурированный 3D-ассет (GLB/STL)
  для 3D-печати, игровых/рендер-сцен, рекламы товара. Честное ограничение:
  официальный код требует NVIDIA GPU ≥24 ГБ VRAM; на ноутбуке RTX 5090 24 ГБ
  VRAM занята локальной LLM, поэтому локальный запуск возможен только после
  освобождения VRAM. Онлайн-путь — через HF Space.
---

# TRELLIS.2 — фото → 3D-модель

## Что это

Microsoft TRELLIS.2: image-to-3D с генерацией PBR-текстур (base color, normal,
roughness, metallic). Вес модели TRELLIS.2-4B (≈4 млрд параметров) — MIT.
Исходники: <https://github.com/microsoft/TRELLIS.2>, веса на Hugging Face:
`microsoft/TRELLIS.2-4B`, демо-Space: `microsoft/TRELLIS.2` (HF Space, оттуда
и ссылка на третью сторону <https://trellis2.com> — платная, нам не нужна).

Лицензии: код TRELLIS.2 — MIT; зависимости nvdiffrast / nvdiffrec — свои
лицензии; DINOv3 — отдельная лицензия. Коммерческое использование моделей
разрешено по MIT, но DINOv3 требует соблюдения её условий.

## Ограничения (знать заранее)

- Нужна NVIDIA GPU с **≥24 ГБ VRAM** (проверено авторами на A100/H100).
- На ноутбуке: RTX 5090 Laptop, 24 463 МиБ VRAM, но ~15 600 МиБ держит локальная
  LLM (llama.cpp). Пока она запущена — VRAM для TRELLIS.2 нет.
- Conda-окружение `trellis2`: PyTorch 2.6.0 + CUDA 12.4, `flash-attn` по
  умолчанию, `xformers` как фолбэк через `ATTN_BACKEND=xformers`.
  На Windows установка `flash-attn` проблематична → использовать `xformers`.
- Локальная установка ~10–20 ГБ на диск (модель + окружение). Ставить только
  по явному «да» Алексея.

## Как применять

### Путь 1 — онлайн, без установки (рекомендуем сейчас)

1. Открыть <https://huggingface.co/spaces/microsoft/TRELLIS.2>.
2. Загрузить фото (jpg/png, один предмет, читаемый силуэт).
3. Скачать результат: GLB (с PBR-текстурами) и/или STL.
4. Проверить файл: число полигонов, размер текстур 1K/2K/4K, отсутствие
   «размытых» зон. При необходимости перегенерировать с другим seed.

### Путь 2 — локально на ноутбуке (по «да»)

```bash
# 1. освободить VRAM: остановить локальную LLM (llama.cpp на порту 11434)
# 2. conda create -n trellis2 python=3.12 -y && conda activate trellis2
# 3. pip install torch==2.6.0 torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124
# 4. pip install -e .[flash_attn]      # или xformers на Windows:
#    pip install xformers && set ATTN_BACKEND=xformers
# 5. huggingface-cli download microsoft/TRELLIS.2-4B --local-dir ckpts/TRELLIS.2-4B
# 6. python app.py --model ckpts/TRELLIS.2-4B --port 8000
# 7. python example_texturing.py <input.png> --output_dir out/
```
Веса с HF — публичные, без аккаунта и оплаты; аккаунт нужен только если
использовать gated-репозитории.

## Ограничения навыка

- Не запускать локальную установку без явного согласия: это десятки ГБ и
  полная занятость GPU.
- Не платить за сторонние демо (trellis2.com) — есть бесплатный HF Space.
- Результат — «примерная» 3D-реконструкция: для продакшена (рендер, печать)
  обязательна ручная доводка; геометрия может быть не watertight.

## Verify

- Назван источник (репозиторий/HF) и лицензия (MIT).
- Указано, какой путь использован: онлайн Space или локально.
- Для локального пути — подтверждено, что VRAM освобождена.
