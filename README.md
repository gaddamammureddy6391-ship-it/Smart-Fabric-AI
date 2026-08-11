# 🧵 SmartFabric AI

SmartFabric AI is an AI-powered fashion and fabric utilization platform that helps users transform available fabric into practical garment designs.

The system analyzes a fabric image, considers its dimensions and user preferences, recommends suitable garments, generates AI-based design concepts, and stores previously generated designs.

---

## 🎯 Project Objective

The main objective of SmartFabric AI is to reduce fabric wastage and help users make better fashion-design decisions using Generative AI.

Users can:

- Upload a fabric image
- Enter fabric length and width
- Analyze fabric characteristics
- Get suitable garment recommendations
- Generate customized garment designs
- Optimize fabric usage
- View previously generated designs

---

## ✨ Core Features

### 🔍 1. Fabric Analysis

Users upload an image of their fabric.

The AI analyzes:

- Fabric type
- Color
- Pattern
- Texture
- Suitable garments
- Fabric usability
- Waste risk
- Construction suggestions

---

### 👗 2. AI Design Generator

Users can specify:

- Garment type
- Silhouette
- Neckline
- Sleeve style
- Fashion style
- Additional design preferences

The AI generates a detailed garment design specification and visual design concept.

---

### 💡 3. Smart Recommendations

The system recommends garments based on:

- Fabric dimensions
- Fabric characteristics
- Occasion
- User preference
- Estimated fabric requirements
- Fabric waste

---

### ♻️ 4. Fabric Optimization

SmartFabric AI estimates:

- Fabric utilization
- Remaining fabric
- Waste percentage
- Suitable garment options

The goal is to maximize fabric usage while minimizing waste.

---

### 🗂️ 5. Design History

Generated designs are stored in a local SQLite database.

Users can view:

- Previous designs
- Fabric information
- Design specifications
- Generated images
- Creation date

---

# 🏗️ Project Architecture

```text
                         SmartFabric AI
                                │
                                ▼
                        Flask Frontend
                                │
             ┌──────────────────┼──────────────────┐
             │                  │                  │
             ▼                  ▼                  ▼
         Templates            AJAX APIs          Static
             │
             ▼
          Services
             │
       ┌─────┼───────────────┐
       │     │               │
       ▼     ▼               ▼
     Fabric Recommendation Image
    Service    Service      Service
       │
       ▼
        AI Layer
       │
 ┌─────┼───────────────┐
 │     │               │
 ▼     ▼               ▼
Gemini Fabric       Design
Client Analyzer    Generator
       │
       ▼
   Prompt Builder
       │
       ▼
    Gemini AI
       │
       ▼
   AI Results
       │
       ▼
     SQLite
    Database