##!/usr/bin/env python3
"""
YOLO Annotator Local - Versión Mejorada
Con navegación, undo, escape y más funciones
"""
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox, ttk
import os
import json
from pathlib import Path
import shutil

class YOLOAnnotatorImproved:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("YOLO Annotator Pro v2.0")
        self.root.geometry("1400x900")
        
        # Variables de estado
        self.image_dir = ""
        self.images = []
        self.current_idx = -1
        self.annotations = []
        self.classes = ["objeto"]
        self.current_class = 0
        self.all_annotations = {}  # Guardar todas las anotaciones
        
        # Variables de dibujo
        self.drawing = False
        self.start_x = 0
        self.start_y = 0
        self.current_rect = None
        self.temp_rectangles = []  # Para undo temporal
        self.rectangles = []  # Rectángulos dibujados
        
        # Variables de UI
        self.photo = None
        self.canvas_img = None
        
        # Configurar interfaz
        self.setup_ui()
        
        # Bind teclas
        self.setup_keybinds()
        
        # Centrar ventana
        self.center_window()
        
    def setup_ui(self):
        """Configurar interfaz mejorada"""
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # ===== PANEL IZQUIERDO (Controles) =====
        left_panel = ttk.Frame(main_frame, width=250)
        left_panel.pack(side=tk.LEFT, fill=tk.Y)
        left_panel.pack_propagate(False)
        
        # --- Botones principales ---
        ttk.Label(left_panel, text="YOLO Annotator", font=("Arial", 14, "bold")).pack(pady=10)
        
        btn_frame = ttk.Frame(left_panel)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(btn_frame, text="📁 Abrir Carpeta", 
                  command=self.open_folder).pack(fill=tk.X, pady=2)
        
        ttk.Button(btn_frame, text="📂 Exportar Dataset", 
                  command=self.export_dataset).pack(fill=tk.X, pady=2)
        
        # --- Navegación de imágenes ---
        nav_frame = ttk.LabelFrame(left_panel, text="Navegación", padding=10)
        nav_frame.pack(fill=tk.X, padx=5, pady=10)
        
        nav_btns = ttk.Frame(nav_frame)
        nav_btns.pack(fill=tk.X)
        
        ttk.Button(nav_btns, text="◀ Anterior", 
                  command=self.prev_image, width=10).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(nav_btns, text="▶ Siguiente", 
                  command=self.next_image, width=10).pack(side=tk.RIGHT, padx=2)
        
        # Contador
        self.counter_var = tk.StringVar(value="0/0")
        ttk.Label(nav_frame, textvariable=self.counter_var).pack(pady=5)
        
        # --- Clases ---
        class_frame = ttk.LabelFrame(left_panel, text="Clases", padding=10)
        class_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Lista de clases
        self.class_listbox = tk.Listbox(class_frame, height=8, bg="#f0f0f0")
        self.class_listbox.pack(fill=tk.BOTH, expand=True, pady=(0,5))
        self.class_listbox.bind('<<ListboxSelect>>', self.on_class_select)
        
        # Botones de clase
        class_btns = ttk.Frame(class_frame)
        class_btns.pack(fill=tk.X)
        
        ttk.Button(class_btns, text="➕", width=5,
                  command=self.add_class).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(class_btns, text="🗑️", width=5,
                  command=self.delete_class).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(class_btns, text="✏️", width=5,
                  command=self.edit_class).pack(side=tk.LEFT, padx=2)
        
        # --- Lista de imágenes ---
        img_frame = ttk.LabelFrame(left_panel, text="Imágenes", padding=10)
        img_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.image_listbox = tk.Listbox(img_frame, height=15, bg="#f0f0f0")
        self.image_listbox.pack(fill=tk.BOTH, expand=True)
        self.image_listbox.bind('<<ListboxSelect>>', self.on_image_select)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.image_listbox)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.image_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.image_listbox.yview)
        
        # ===== PANEL CENTRAL (Imagen) =====
        center_panel = ttk.Frame(main_frame)
        center_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
        
        # Canvas para imagen
        canvas_frame = ttk.Frame(center_panel)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(canvas_frame, bg="#2d2d2d", cursor="cross")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Barra de herramientas sobre la imagen
        tool_frame = ttk.Frame(center_panel)
        tool_frame.pack(fill=tk.X, pady=(5,0))
        
        ttk.Button(tool_frame, text="↺ Deshacer (Ctrl+Z)", 
                  command=self.undo_last).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(tool_frame, text="🗑️ Eliminar Todas", 
                  command=self.delete_all).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(tool_frame, text="💾 Guardar (Ctrl+S)", 
                  command=self.save_current).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(tool_frame, text="🔍 Zoom +", 
                  command=self.zoom_in).pack(side=tk.RIGHT, padx=2)
        
        ttk.Button(tool_frame, text="🔍 Zoom -", 
                  command=self.zoom_out).pack(side=tk.RIGHT, padx=2)
        
        # ===== PANEL DERECHO (Información) =====
        right_panel = ttk.Frame(main_frame, width=300)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        right_panel.pack_propagate(False)
        
        # Anotaciones actuales
        ann_frame = ttk.LabelFrame(right_panel, text="Anotaciones Actuales", padding=10)
        ann_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Texto con scroll para anotaciones
        self.ann_text = tk.Text(ann_frame, height=15, width=30, bg="#f8f8f8")
        self.ann_text.pack(fill=tk.BOTH, expand=True)
        
        # Botones de anotaciones
        ann_btns = ttk.Frame(ann_frame)
        ann_btns.pack(fill=tk.X, pady=(5,0))
        
        ttk.Button(ann_btns, text="🗑️ Eliminar Sel.", 
                  command=self.delete_selected_annotation, width=12).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(ann_btns, text="📋 Copiar", 
                  command=self.copy_annotations, width=12).pack(side=tk.RIGHT, padx=2)
        
        # Estadísticas
        stats_frame = ttk.LabelFrame(right_panel, text="Estadísticas", padding=10)
        stats_frame.pack(fill=tk.X, pady=5)
        
        self.stats_var = tk.StringVar(value="Imágenes: 0\nAnotaciones: 0")
        ttk.Label(stats_frame, textvariable=self.stats_var, justify=tk.LEFT).pack(anchor=tk.W)
        
        # Estado
        status_frame = ttk.LabelFrame(right_panel, text="Estado", padding=10)
        status_frame.pack(fill=tk.X, pady=5)
        
        self.status_var = tk.StringVar(value="Listo. Presiona 'Esc' para cancelar.")
        ttk.Label(status_frame, textvariable=self.status_var, wraplength=250).pack(anchor=tk.W)
        
        # ===== BARRA INFERIOR =====
        bottom_frame = ttk.Frame(self.root)
        bottom_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.progress_var = tk.StringVar(value="")
        ttk.Label(bottom_frame, textvariable=self.progress_var).pack(side=tk.LEFT, padx=5)
        
        self.info_var = tk.StringVar(value="Selecciona una carpeta para comenzar")
        ttk.Label(bottom_frame, textvariable=self.info_var).pack(side=tk.RIGHT, padx=5)
        
        # Bind eventos del canvas
        self.canvas.bind("<ButtonPress-1>", self.start_draw)
        self.canvas.bind("<B1-Motion>", self.drawing_drag)
        self.canvas.bind("<ButtonRelease-1>", self.end_draw)
        
    def setup_keybinds(self):
        """Configurar atajos de teclado"""
        # Navegación
        self.root.bind('<Right>', lambda e: self.next_image())
        self.root.bind('<Left>', lambda e: self.prev_image())
        self.root.bind('<Control-Right>', lambda e: self.next_image(save=False))
        self.root.bind('<Control-Left>', lambda e: self.prev_image(save=False))
        
        # Acciones
        self.root.bind('<Control-s>', lambda e: self.save_current())
        self.root.bind('<Control-z>', lambda e: self.undo_last())
        self.root.bind('<Delete>', lambda e: self.delete_selected_annotation())
        self.root.bind('<Escape>', lambda e: self.cancel_drawing())
        
        # Números para clases
        for i in range(10):
            self.root.bind(str(i), lambda e, idx=i: self.select_class_by_number(idx))
        
        # Guardar y salir
        self.root.bind('<Control-q>', lambda e: self.quit_app())
        
    def open_folder(self):
        """Abrir carpeta con imágenes"""
        folder = filedialog.askdirectory(title="Seleccionar carpeta de imágenes")
        if folder:
            self.image_dir = folder
            self.images = []
            
            # Buscar imágenes
            extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp']
            for ext in extensions:
                self.images.extend([
                    os.path.join(folder, f) for f in os.listdir(folder) 
                    if f.lower().endswith(ext)
                ])
            
            if not self.images:
                messagebox.showwarning("Sin imágenes", "No se encontraron imágenes en la carpeta")
                return
            
            self.images.sort()
            self.update_image_list()
            
            # Cargar primera imagen
            self.load_image(0)
            
            self.info_var.set(f"{len(self.images)} imágenes cargadas")
            self.update_stats()
    
    def update_image_list(self):
        """Actualizar lista de imágenes"""
        self.image_listbox.delete(0, tk.END)
        
        for i, img_path in enumerate(self.images):
            img_name = os.path.basename(img_path)
            
            # Marcar si tiene anotaciones guardadas
            base_name = os.path.splitext(img_path)[0]
            txt_file = base_name + '.txt'
            
            if os.path.exists(txt_file):
                # Contar anotaciones en el archivo
                try:
                    with open(txt_file, 'r') as f:
                        lines = f.readlines()
                        ann_count = len([l for l in lines if l.strip()])
                        img_name += f" ✓({ann_count})"
                except:
                    img_name += " ✓"
            
            self.image_listbox.insert(tk.END, img_name)
            
            # Colorear si es la imagen actual
            if i == self.current_idx:
                self.image_listbox.itemconfig(i, {'bg': '#e0e0ff'})
    
    def load_image(self, idx):
        """Cargar imagen específica"""
        if not self.images or idx < 0 or idx >= len(self.images):
            return
        
        # Guardar anotaciones actuales si hay
        if self.current_idx >= 0 and self.images:
            current_img = self.images[self.current_idx]
            self.all_annotations[current_img] = self.annotations.copy()
        
        self.current_idx = idx
        img_path = self.images[idx]
        
        # Limpiar canvas y anotaciones temporales
        self.canvas.delete("all")
        self.annotations = []
        self.rectangles = []
        self.temp_rectangles = []
        
        # Cargar imagen
        try:
            from PIL import Image, ImageTk
            img = Image.open(img_path)
            
            # Guardar dimensiones originales
            self.original_width, self.original_height = img.size
            
            # Redimensionar para que quepa en el canvas
            canvas_width = self.canvas.winfo_width() or 800
            canvas_height = self.canvas.winfo_height() or 600
            
            # Calcular escala manteniendo proporción
            scale_w = canvas_width / self.original_width
            scale_h = canvas_height / self.original_height
            self.scale = min(scale_w, scale_h, 1.0)  # No ampliar más del 100%
            
            new_width = int(self.original_width * self.scale)
            new_height = int(self.original_height * self.scale)
            
            img_resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Crear PhotoImage
            self.photo = ImageTk.PhotoImage(img_resized)
            self.canvas_img = self.canvas.create_image(
                (canvas_width - new_width) // 2,
                (canvas_height - new_height) // 2,
                anchor=tk.NW,
                image=self.photo
            )
            
            # Guardar offset para cálculos
            self.offset_x = (canvas_width - new_width) // 2
            self.offset_y = (canvas_height - new_height) // 2
            
            # Cargar anotaciones existentes
            self.load_existing_annotations(img_path)
            
            # Actualizar UI
            self.update_counter()
            self.update_annotation_text()
            self.update_image_list()  # Resaltar imagen actual
            
            self.info_var.set(f"Imagen {idx+1}/{len(self.images)}: {os.path.basename(img_path)}")
            self.status_var.set(f"Clase: {self.classes[self.current_class]} | Presiona 'Esc' para cancelar dibujo")
            
        except ImportError:
            messagebox.showerror("Error", "Se requiere PIL/Pillow. Instala con: pip install pillow")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar la imagen:\n{str(e)}")
    
    def load_existing_annotations(self, img_path):
        """Cargar anotaciones existentes desde archivo .txt"""
        txt_file = os.path.splitext(img_path)[0] + '.txt'
        self.annotations = []
        
        if os.path.exists(txt_file):
            try:
                with open(txt_file, 'r') as f:
                    lines = f.readlines()
                    
                    for line in lines:
                        parts = line.strip().split()
                        if len(parts) == 5:
                            class_id = int(parts[0])
                            x_center, y_center, w, h = map(float, parts[1:])
                            
                            # Convertir de YOLO a píxeles (coordenadas originales)
                            x1 = (x_center - w/2) * self.original_width
                            y1 = (y_center - h/2) * self.original_height
                            x2 = (x_center + w/2) * self.original_width
                            y2 = (y_center + h/2) * self.original_height
                            
                            # Escalar a tamaño de visualización
                            x1_scaled = x1 * self.scale + self.offset_x
                            y1_scaled = y1 * self.scale + self.offset_y
                            x2_scaled = x2 * self.scale + self.offset_x
                            y2_scaled = y2 * self.scale + self.offset_y
                            
                            # Guardar anotación
                            ann = {
                                'class_id': class_id,
                                'original_bbox': (x1, y1, x2, y2),
                                'scaled_bbox': (x1_scaled, y1_scaled, x2_scaled, y2_scaled),
                                'class_name': self.classes[class_id] if class_id < len(self.classes) else f"Clase {class_id}"
                            }
                            self.annotations.append(ann)
                            
                            # Dibujar en canvas
                            color = self.get_class_color(class_id)
                            rect_id = self.canvas.create_rectangle(
                                x1_scaled, y1_scaled, x2_scaled, y2_scaled,
                                outline=color, width=2, tags="annotation"
                            )
                            
                            # Etiqueta
                            self.canvas.create_text(
                                x1_scaled + 5, y1_scaled + 5,
                                text=ann['class_name'],
                                fill=color, anchor=tk.NW,
                                font=("Arial", 10, "bold"),
                                tags="annotation"
                            )
                            
                            self.rectangles.append(rect_id)
                
                self.status_var.set(f"Cargadas {len(self.annotations)} anotaciones")
                
            except Exception as e:
                self.status_var.set(f"Error cargando anotaciones: {str(e)}")
    
    def start_draw(self, event):
        """Iniciar dibujo de bounding box"""
        # Verificar que el clic fue dentro de la imagen
        if (event.x < self.offset_x or event.x > self.offset_x + self.original_width * self.scale or
            event.y < self.offset_y or event.y > self.offset_y + self.original_height * self.scale):
            return
        
        self.drawing = True
        self.start_x = event.x
        self.start_y = event.y
        
        # Crear rectángulo temporal
        self.current_rect = self.canvas.create_rectangle(
            event.x, event.y, event.x, event.y,
            outline=self.get_class_color(self.current_class),
            width=2, dash=(5, 5),
            tags="temp"
        )
        
        self.status_var.set("Arrastra para crear el bounding box. Suelta para terminar.")
    
    def drawing_drag(self, event):
        """Dibujar mientras se arrastra"""
        if self.drawing and self.current_rect:
            self.canvas.coords(
                self.current_rect,
                self.start_x, self.start_y,
                event.x, event.y
            )
    
    def end_draw(self, event):
        """Terminar dibujo de bounding box"""
        if not self.drawing or not self.current_rect:
            return
        
        self.drawing = False
        
        # Obtener coordenadas finales
        end_x = max(min(event.x, self.offset_x + self.original_width * self.scale), self.offset_x)
        end_y = max(min(event.y, self.offset_y + self.original_height * self.scale), self.offset_y)
        
        start_x = max(min(self.start_x, self.offset_x + self.original_width * self.scale), self.offset_x)
        start_y = max(min(self.start_y, self.offset_y + self.original_height * self.scale), self.offset_y)
        
        # Verificar tamaño mínimo
        if abs(end_x - start_x) < 10 or abs(end_y - start_y) < 10:
            self.canvas.delete(self.current_rect)
            self.status_var.set("Bounding box demasiado pequeño. Intenta de nuevo.")
            return
        
        # Calcular coordenadas originales (sin escala)
        x1_original = (start_x - self.offset_x) / self.scale
        y1_original = (start_y - self.offset_y) / self.scale
        x2_original = (end_x - self.offset_x) / self.scale
        y2_original = (end_y - self.offset_y) / self.scale
        
        # Asegurar orden correcto
        x1_original, x2_original = sorted([x1_original, x2_original])
        y1_original, y2_original = sorted([y1_original, y2_original])
        
        # Crear anotación
        annotation = {
            'class_id': self.current_class,
            'original_bbox': (x1_original, y1_original, x2_original, y2_original),
            'scaled_bbox': (start_x, start_y, end_x, end_y),
            'class_name': self.classes[self.current_class]
        }
        
        # Agregar a la lista
        self.annotations.append(annotation)
        
        # Reemplazar rectángulo temporal por permanente
        self.canvas.delete(self.current_rect)
        
        color = self.get_class_color(self.current_class)
        rect_id = self.canvas.create_rectangle(
            start_x, start_y, end_x, end_y,
            outline=color, width=2,
            tags="annotation"
        )
        
        # Etiqueta
        self.canvas.create_text(
            start_x + 5, start_y + 5,
            text=self.classes[self.current_class],
            fill=color, anchor=tk.NW,
            font=("Arial", 10, "bold"),
            tags="annotation"
        )
        
        self.rectangles.append(rect_id)
        self.temp_rectangles.append(rect_id)
        
        # Actualizar UI
        self.update_annotation_text()
        self.update_stats()
        self.status_var.set(f"Anotación agregada: {self.classes[self.current_class]}. Total: {len(self.annotations)}")
    
    def cancel_drawing(self):
        """Cancelar dibujo en curso (tecla Escape)"""
        if self.drawing and self.current_rect:
            self.canvas.delete(self.current_rect)
            self.drawing = False
            self.current_rect = None
            self.status_var.set("Dibujo cancelado.")
        elif self.temp_rectangles:
            # Eliminar última anotación temporal
            last_rect = self.temp_rectangles.pop()
            self.canvas.delete(last_rect)
            if self.annotations:
                self.annotations.pop()
            self.update_annotation_text()
            self.status_var.set("Última anotación eliminada.")
    
    def next_image(self, save=True):
        """Ir a la siguiente imagen"""
        if not self.images:
            return
        
        if save:
            self.save_current()
        
        if self.current_idx < len(self.images) - 1:
            self.load_image(self.current_idx + 1)
    
    def prev_image(self, save=True):
        """Ir a la imagen anterior"""
        if not self.images:
            return
        
        if save:
            self.save_current()
        
        if self.current_idx > 0:
            self.load_image(self.current_idx - 1)
    
    def on_image_select(self, event):
        """Seleccionar imagen de la lista"""
        selection = self.image_listbox.curselection()
        if selection:
            idx = selection[0]
            if idx != self.current_idx:
                self.save_current()
                self.load_image(idx)
    
    def save_current(self):
        """Guardar anotaciones de la imagen actual"""
        if self.current_idx < 0 or not self.images:
            return
        
        img_path = self.images[self.current_idx]
        txt_path = os.path.splitext(img_path)[0] + '.txt'
        
        try:
            with open(txt_path, 'w') as f:
                for ann in self.annotations:
                    x1, y1, x2, y2 = ann['original_bbox']
                    
                    # Convertir a formato YOLO
                    x_center = ((x1 + x2) / 2) / self.original_width
                    y_center = ((y1 + y2) / 2) / self.original_height
                    width = abs(x2 - x1) / self.original_width
                    height = abs(y2 - y1) / self.original_height
                    
                    f.write(f"{ann['class_id']} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")
            
            # Actualizar lista de imágenes
            self.update_image_list()
            
            self.status_var.set(f"Anotaciones guardadas: {len(self.annotations)} bboxes")
            return True
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar:\n{str(e)}")
            return False
    
    def undo_last(self):
        """Deshacer última anotación"""
        if self.rectangles:
            # Eliminar último rectángulo del canvas
            last_rect = self.rectangles.pop()
            self.canvas.delete(last_rect)
            
            # También eliminar texto asociado (buscar cerca del rectángulo)
            bbox = self.canvas.bbox(last_rect)
            if bbox:
                # Buscar elementos de texto cerca de este bbox
                items = self.canvas.find_overlapping(*bbox)
                for item in items:
                    if item != last_rect:
                        self.canvas.delete(item)
            
            # Eliminar de las listas
            if self.annotations:
                self.annotations.pop()
            
            if self.temp_rectangles and last_rect in self.temp_rectangles:
                self.temp_rectangles.remove(last_rect)
            
            self.update_annotation_text()
            self.update_stats()
            self.status_var.set("Última anotación deshecha.")
    
    def delete_all(self):
        """Eliminar todas las anotaciones de la imagen actual"""
        if messagebox.askyesno("Confirmar", "¿Eliminar TODAS las anotaciones de esta imagen?"):
            # Eliminar del canvas
            self.canvas.delete("annotation")
            
            # Limpiar listas
            self.annotations = []
            self.rectangles = []
            self.temp_rectangles = []
            
            # Actualizar UI
            self.update_annotation_text()
            self.update_stats()
            self.status_var.set("Todas las anotaciones eliminadas.")
    
    def delete_selected_annotation(self):
        """Eliminar anotación seleccionada en el texto"""
        # Por ahora, elimina la última (se puede mejorar para selección)
        self.undo_last()
    
    def add_class(self):
        """Agregar nueva clase"""
        name = simpledialog.askstring("Nueva Clase", "Nombre de la clase:")
        if name and name.strip():
            self.classes.append(name.strip())
            self.update_class_list()
            self.status_var.set(f"Clase agregada: {name}")
    
    def edit_class(self):
        """Editar clase seleccionada"""
        selection = self.class_listbox.curselection()
        if selection:
            idx = selection[0]
            current = self.classes[idx]
            new_name = simpledialog.askstring("Editar Clase", "Nuevo nombre:", initialvalue=current)
            if new_name and new_name.strip():
                self.classes[idx] = new_name.strip()
                self.update_class_list()
                self.status_var.set(f"Clase actualizada: {new_name}")
    
    def delete_class(self):
        """Eliminar clase seleccionada"""
        selection = self.class_listbox.curselection()
        if selection:
            idx = selection[0]
            name = self.classes[idx]
            if messagebox.askyesno("Confirmar", f"¿Eliminar la clase '{name}'?\nEsto afectará las anotaciones existentes."):
                del self.classes[idx]
                self.update_class_list()
                self.status_var.set(f"Clase eliminada: {name}")
    
    def update_class_list(self):
        """Actualizar lista de clases"""
        self.class_listbox.delete(0, tk.END)
        for i, cls in enumerate(self.classes):
            self.class_listbox.insert(tk.END, f"{i}: {cls}")
        
        # Seleccionar primera clase si existe
        if self.classes:
            self.class_listbox.selection_set(self.current_class)
    
    def on_class_select(self, event):
        """Seleccionar clase de la lista"""
        selection = self.class_listbox.curselection()
        if selection:
            self.current_class = selection[0]
            self.status_var.set(f"Clase seleccionada: {self.classes[self.current_class]}")
    
    def select_class_by_number(self, num):
        """Seleccionar clase por número (0-9)"""
        if num < len(self.classes):
            self.current_class = num
            self.class_listbox.selection_clear(0, tk.END)
            self.class_listbox.selection_set(num)
            self.status_var.set(f"Clase {num}: {self.classes[num]}")
    
    def update_annotation_text(self):
        """Actualizar texto de anotaciones"""
        self.ann_text.delete(1.0, tk.END)
        
        for i, ann in enumerate(self.annotations):
            x1, y1, x2, y2 = ann['original_bbox']
            self.ann_text.insert(tk.END, 
                f"{i+1}. {ann['class_name']}\n"
                f"   Pos: ({x1:.0f}, {y1:.0f}) → ({x2:.0f}, {y2:.0f})\n"
                f"   Tamaño: {x2-x1:.0f} × {y2-y1:.0f}\n"
                f"   {'─'*30}\n"
            )
    
    def update_counter(self):
        """Actualizar contador de imágenes"""
        if self.images:
            self.counter_var.set(f"{self.current_idx + 1}/{len(self.images)}")
        else:
            self.counter_var.set("0/0")
    
    def update_stats(self):
        """Actualizar estadísticas"""
        total_ann = sum(len(anns) for anns in self.all_annotations.values()) + len(self.annotations)
        self.stats_var.set(f"Imágenes: {len(self.images)}\nAnotaciones: {total_ann}\nClases: {len(self.classes)}")
    
    def get_class_color(self, class_id):
        """Obtener color para una clase"""
        colors = [
            "#FF0000", "#00FF00", "#0000FF", "#FFFF00", "#FF00FF",
            "#00FFFF", "#FFA500", "#800080", "#008000", "#800000",
            "#008080", "#000080", "#FF4500", "#DA70D6", "#32CD32"
        ]
        return colors[class_id % len(colors)]
    
    def zoom_in(self):
        """Acercar zoom"""
        # Por simplicidad, recargar la imagen con diferente escala
        if hasattr(self, 'scale'):
            self.scale = min(self.scale * 1.2, 3.0)  # Máximo 300%
            self.load_image(self.current_idx)  # Recargar con nueva escala
    
    def zoom_out(self):
        """Alejar zoom"""
        if hasattr(self, 'scale'):
            self.scale = max(self.scale / 1.2, 0.1)  # Mínimo 10%
            self.load_image(self.current_idx)
    
    def copy_annotations(self):
        """Copiar anotaciones al portapapeles"""
        if self.annotations:
            yolo_text = ""
            for ann in self.annotations:
                x1, y1, x2, y2 = ann['original_bbox']
                x_center = ((x1 + x2) / 2) / self.original_width
                y_center = ((y1 + y2) / 2) / self.original_height
                width = abs(x2 - x1) / self.original_width
                height = abs(y2 - y1) / self.original_height
                
                yolo_text += f"{ann['class_id']} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n"
            
            self.root.clipboard_clear()
            self.root.clipboard_append(yolo_text)
            self.status_var.set("Anotaciones copiadas al portapapeles (formato YOLO)")
    
    def export_dataset(self):
        """Exportar dataset completo a formato YOLO"""
        if not self.images:
            messagebox.showwarning("Sin datos", "No hay imágenes para exportar")
            return
        
        # Guardar imagen actual
        self.save_current()
        
        # Pedir directorio de salida
        output_dir = filedialog.askdirectory(title="Seleccionar carpeta para exportar dataset")
        if not output_dir:
            return
        
        try:
            # Crear estructura YOLO
            os.makedirs(os.path.join(output_dir, "images"), exist_ok=True)
            os.makedirs(os.path.join(output_dir, "labels"), exist_ok=True)
            
            # Copiar imágenes y anotaciones
            copied_count = 0
            for img_path in self.images:
                txt_path = os.path.splitext(img_path)[0] + '.txt'
                
                if os.path.exists(txt_path):
                    # Copiar imagen
                    img_name = os.path.basename(img_path)
                    dest_img = os.path.join(output_dir, "images", img_name)
                    shutil.copy2(img_path, dest_img)
                    
                    # Copiar anotaciones
                    dest_txt = os.path.join(output_dir, "labels", os.path.splitext(img_name)[0] + '.txt')
                    shutil.copy2(txt_path, dest_txt)
                    
                    copied_count += 1
            
            # Crear archivo classes.txt
            classes_file = os.path.join(output_dir, "classes.txt")
            with open(classes_file, 'w') as f:
                for cls in self.classes:
                    f.write(f"{cls}\n")
            
            # Crear dataset.yaml
            yaml_content = f"""# Dataset YOLO
path: {output_dir}
train: images
val: images
test: images

nc: {len(self.classes)}
names: {self.classes}
"""
            
            yaml_file = os.path.join(output_dir, "dataset.yaml")
            with open(yaml_file, 'w') as f:
                f.write(yaml_content)
            
            messagebox.showinfo("Exportación completada",
                              f"Dataset exportado a:\n{output_dir}\n\n"
                              f"Imágenes: {copied_count}/{len(self.images)}\n"
                              f"Clases: {len(self.classes)}\n\n"
                              f"Estructura:\n"
                              f"• dataset.yaml\n"
                              f"• classes.txt\n"
                              f"• images/\n"
                              f"• labels/")
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar:\n{str(e)}")
    
    def center_window(self):
        """Centrar la ventana en la pantalla"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def quit_app(self):
        """Salir de la aplicación"""
        if messagebox.askyesno("Salir", "¿Guardar cambios antes de salir?"):
            self.save_current()
        self.root.quit()
    
    def run(self):
        """Ejecutar aplicación"""
        self.root.protocol("WM_DELETE_WINDOW", self.quit_app)
        self.root.mainloop()

if __name__ == "__main__":
    # Verificar dependencias
    try:
        from PIL import Image, ImageTk
        app = YOLOAnnotatorImproved()
        app.run()
    except ImportError:
        print("ERROR: Se requiere PIL/Pillow.")
        print("Instala con: pip install pillow")
        response = input("¿Instalar Pillow ahora? (s/n): ")
        if response.lower() == 's':
            import subprocess
            subprocess.run(["pip", "install", "pillow"])
            print("Reinicia la aplicación.")