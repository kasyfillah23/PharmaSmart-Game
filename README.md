# 💊 PharmaSmart

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pygame](https://img.shields.io/badge/Pygame-2.5%2B-10B981?style=for-the-badge&logo=python&logoColor=white)
![Architecture](https://img.shields.io/badge/Architecture-Object--Oriented-2563EB?style=for-the-badge)
![Genre](https://img.shields.io/badge/Genre-Time--Management%20Sim-F59E0B?style=for-the-badge)

**PharmaSmart** is a fast-paced 2D top-down pharmacy simulation and time-management game built with Python and Pygame. Inspired by *Overcooked* and *Diner Dash*, players step into the role of a clinical pharmacist—diagnosing incoming prescriptions, adapting dosages across patient age demographics, compounding medications from stock shelves, and delivering accurate care before patience runs out.

---

## ✨ Key Features

* **Hybrid Gameplay Loop (2D Arena + Clinical GUI)**  
  Navigate freely across a 2D pixel-art pharmacy floor to interact with the **Dispensing Counter**, **OTC & Prescription Shelves**, and **Return Tower**, seamlessly transitioning into multi-stage clinical interfaces for prescription review, medicine compounding, and receipt validation.
* **Dynamic Patient Queue & Patience Mechanics**  
  Powered by a real-time FIFO queue (`collections.deque`), patients arrive dynamically with distinct patience decay rates and age-specific clinical requirements.
* **Authentic Pharmacy Logic**  
  * **Adaptive Dosage Rules:** Automatically enforces age-based dosage guidelines (*Pediatric 50%*, *Adult 100%*, *Geriatric 75% + blood pressure monitoring*).
  * **Formulation-Specific Instructions:** Generates tailored consumption instructions on final receipts depending on whether the dispensed item is a **Tablet**, **Syrup**, or **Capsule**.
  * **Rush Tip & Reputation System:** Earn bonus coins (`+25 Rush Tip`) for rapid, accurate service, or risk losing pharmacy reputation stars when orders are mishandled or patients walk out.
* **Custom Pixel-Art & Chiptune Audio**  
  Features 13 unique character sprites, custom pharmacy furniture assets, item icons, and a built-in chiptune BGM loop (`bgm_apotek.ogg`) with instant mute toggle (`[M]`).

---

## 🏗️ Software Architecture

PharmaSmart is engineered around strict **Object-Oriented Programming (OOP)** principles to keep game state, domain rules, and rendering cleanly decoupled:

| Module | Responsibility |
| :--- | :--- |
| `models.py` | Core domain entities, encapsulated business state, inheritance hierarchies, polymorphic behaviors, and FIFO queue management. |
| `gui_screens.py` | Event handling and rendering for the 3-step clinical dispensing workflow (Prescription Card, Shelf & Tray Builder, Evaluation Receipt). |
| `main_game.py` | 60 FPS game loop, AABB collision detection, spatial interaction zones, real-time patience timers, and audio mixer control. |

### OOP Design Breakdown (`models.py`)

* **Encapsulation:** Critical state attributes—such as `__koin`, `__reputasi`, and `__nampan` (`Apotek`), `__kesabaran` (`Pasien`), and `__stok` (`Obat`)—are strictly private (`__`) and mutated exclusively through validated methods (`kurangi_stok()`, `tambah_stok()`, `proses_pelayanan()`).
* **Inheritance:**
  * `Pasien` $\rightarrow$ `PasienAnak`, `PasienDewasa`, `PasienLansia`
  * `Obat` $\rightarrow$ `ObatTablet`, `ObatSirup`, `ObatKapsul`
* **Polymorphism (Method Overriding):**
  * `ambil_dosis()` and `laju_kesabaran()` dynamically alter clinical dosage rules and patience drain speed per patient subclass.
  * `cara_minum()` outputs formulation-specific medical instructions at checkout without conditional branching.

---

## 📂 Project Structure

```text
PharmaSmart-Game/
├── assets/                          # Pixel-art sprites, furniture, icons & BGM audio
├── models.py                        # OOP domain models, hierarchies & FIFO queue
├── gui_screens.py                   # 3-stage clinical dispensing GUI screens
├── main_game.py                     # Main 2D game engine & collision/timer loop
├── requirements.txt                 # Python dependencies
├── Laporan_UAS_PBO_PharmaSmart.pdf  # Technical Design Document & UML Class Diagram
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites
* Python **3.10** or higher
* `pip` package manager

### Installation & Run

1. **Clone the repository**
   ```bash
   git clone [https://github.com/kasyfillah23/PharmaSmart-Game.git](https://github.com/kasyfillah23/PharmaSmart-Game.git)
   cd PharmaSmart-Game
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch the game**
   ```bash
   python main_game.py
   ```

---

## 🎮 Controls

| Key | Action |
| :--- | :--- |
| **`W` `A` `S` `D`** / **`Arrow Keys`** | Move the pharmacist around the dispensary |
| **`E`** | Interact with **Dispensing Counter** (call/serve patient), **Medicine Shelves** (open compounding UI), or **Return Tower** (clear tray) |
| **`R`** | Restock all medicine shelves (`+3` stock) when near a shelf, or restart shift on Game Over |
| **`M`** | Mute / Unmute background music |
| **`Left Click`** / **`Space`** | Select medicines and navigate clinical GUI screens |

---

## 📘 Technical Documentation

Full architectural breakdown, UML Class Diagram, state flow, and implementation notes are available in the **[Technical Design Document (PDF)](./Laporan_UAS_PBO_PharmaSmart.pdf)**.

---

## 👥 Core Developers

* **Zharfan Kasy'fillah** ([@kasyfillah23](https://github.com/kasyfillah23))
* **Azzahra Cahya S.W.A.**
* **Benedictus Aditya N.**
