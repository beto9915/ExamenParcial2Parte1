import tkinter as tk
from tkinter import messagebox, filedialog


class Candidata:
    def __init__(self, codigo, nombre, edad, institucion, municipio):
        self.codigo = codigo
        self.nombre = nombre
        self.edad = edad
        self.institucion = institucion
        self.municipio = municipio
        self.calificaciones = {}  # clave: nombre_jurado, valor: Calificacion

    def agregar_calificacion(self, jurado, calificacion):
        self.calificaciones[jurado.nombre] = calificacion

    def puntaje_final(self):
        if not self.calificaciones:
            return 0
        return sum(c.promedio() for c in self.calificaciones.values()) / len(self.calificaciones)

    def mostrar_info(self):
        return f"{self.codigo} - {self.nombre} ({self.institucion}, {self.municipio}) | Puntaje Final: {self.puntaje_final():.2f}"

class Jurado:
    def __init__(self, nombre, especialidad):
        self.nombre = nombre
        self.especialidad = especialidad

class Calificacion:
    def __init__(self, cultura, proyeccion, entrevista):
        self.cultura = cultura
        self.proyeccion = proyeccion
        self.entrevista = entrevista

    def promedio(self):
        return (self.cultura + self.proyeccion + self.entrevista) / 3

class Concurso:
    def __init__(self, nombre):
        self.nombre = nombre
        self.candidatas = {}  # clave: código, valor: Candidata
        self.jurados = {}     # clave: nombre, valor: Jurado

    def registrar_candidata(self, codigo, nombre, edad, institucion, municipio):
        if codigo in self.candidatas:
            return f"Error: la candidata con código {codigo} ya existe."
        self.candidatas[codigo] = Candidata(codigo, nombre, edad, institucion, municipio)
        return f"Candidata {nombre} inscrita correctamente."

    def registrar_jurado(self, nombre, especialidad):
        if nombre in self.jurados:
            return f"Error: el jurado {nombre} ya existe."
        self.jurados[nombre] = Jurado(nombre, especialidad)
        return f"Jurado {nombre} registrado correctamente."

    def registrar_calificacion(self, codigo_candidata, nombre_jurado, cultura, proyeccion, entrevista):
        candidata = self.candidatas.get(codigo_candidata)
        jurado = self.jurados.get(nombre_jurado)
        if not candidata:
            return f"Error: no existe la candidata con código {codigo_candidata}."
        if not jurado:
            return f"Error: no existe el jurado {nombre_jurado}."
        calif = Calificacion(cultura, proyeccion, entrevista)
        candidata.agregar_calificacion(jurado, calif)
        return f"Calificación registrada para {candidata.nombre} por {jurado.nombre}."
    def ranking(self):
        if not self.candidatas:
            return "No hay candidatas registradas."
        ordenadas = sorted(self.candidatas.values(), key=lambda c: c.puntaje_final(), reverse=True)
        resultado = "Ranking Final:\n"
        for i, c in enumerate(ordenadas, start=1):
            resultado += f"{i}. {c.mostrar_info()}\n"
        return resultado.strip()

    def guardar(self, archivo):
        with open(archivo, "w", encoding="utf-8") as f:
            for c in self.candidatas.values():
                f.write(f"CANDIDATA|{c.codigo}|{c.nombre}|{c.edad}|{c.institucion}|{c.municipio}\n")
                for jurado, calif in c.calificaciones.items():
                    f.write(f"CALIFICACION|{c.codigo}|{jurado}|{calif.cultura}|{calif.proyeccion}|{calif.entrevista}\n")
            for j in self.jurados.values():
                f.write(f"JURADO|{j.nombre}|{j.especialidad}\n")

    def cargar(self, archivo):
        self.candidatas.clear()
        self.jurados.clear()
        with open(archivo, "r", encoding="utf-8") as f:
            for linea in f:
                datos = linea.strip().split("|")
                if datos[0] == "CANDIDATA":
                    _, codigo, nombre, edad, inst, muni = datos
                    self.candidatas[codigo] = Candidata(codigo, nombre, edad, inst, muni)
                elif datos[0] == "JURADO":
                    _, nombre, esp = datos
                    self.jurados[nombre] = Jurado(nombre, esp)
                elif datos[0] == "CALIFICACION":
                    _, codigo, nombre_jurado, c, p, e = datos
                    if codigo in self.candidatas and nombre_jurado in self.jurados:
                        calif = Calificacion(float(c), float(p), float(e))
                        self.candidatas[codigo].agregar_calificacion(self.jurados[nombre_jurado], calif)



class ConcursoApp:
    def __init__(self):
        self.concurso = Concurso("Reina Independencia 2025")
        self.ventana = tk.Tk()
        self.ventana.title("Reina Independencia 2025")
        self.ventana.geometry("600x400")

        frame = tk.Frame(self.ventana)
        frame.pack(expand=True, fill="both")

        # Botones principales
        tk.Button(frame, text="Registrar Candidata", command=self.registrar_candidata).pack(pady=5)
        tk.Button(frame, text="Registrar Jurado", command=self.registrar_jurado).pack(pady=5)
        tk.Button(frame, text="Registrar Calificación", command=self.registrar_calificacion).pack(pady=5)
        tk.Button(frame, text="Ver Ranking", command=self.mostrar_ranking).pack(pady=5)
        tk.Button(frame, text="Guardar Datos", command=self.guardar).pack(pady=5)
        tk.Button(frame, text="Cargar Datos", command=self.cargar).pack(pady=5)
        self.texto = tk.Text(frame, height=15)
        self.texto.pack(expand=True, fill="both", pady=10)

        self.ventana.mainloop()

    def registrar_candidata(self):
        v = tk.Toplevel(self.ventana)
        v.title("Registrar Candidata")
        entradas = {}
        for label in ["Código", "Nombre", "Edad", "Institución", "Municipio"]:
            tk.Label(v, text=label).pack()
            entradas[label] = tk.Entry(v); entradas[label].pack()
        def guardar():
            msg = self.concurso.registrar_candidata(
                entradas["Código"].get(), entradas["Nombre"].get(), entradas["Edad"].get(),
                entradas["Institución"].get(), entradas["Municipio"].get()
            )
            messagebox.showinfo("Resultado", msg)
            v.destroy()
        tk.Button(v, text="Registrar", command=guardar).pack(pady=5)

    def registrar_jurado(self):
        v = tk.Toplevel(self.ventana)
        v.title("Registrar Jurado")
        tk.Label(v, text="Nombre").pack(); nom = tk.Entry(v); nom.pack()
        tk.Label(v, text="Especialidad").pack(); esp = tk.Entry(v); esp.pack()
        def guardar():
            msg = self.concurso.registrar_jurado(nom.get(), esp.get())
            messagebox.showinfo("Resultado", msg)
            v.destroy()
        tk.Button(v, text="Registrar", command=guardar).pack(pady=5)

    def registrar_calificacion(self):
        if not self.concurso.candidatas or not self.concurso.jurados:
            messagebox.showwarning("Error", "Debe registrar candidatas y jurados primero.")
            return
        v = tk.Toplevel(self.ventana)
        v.title("Registrar Calificación")
        cand_var = tk.StringVar(v); jur_var = tk.StringVar(v)
        cand_var.set(next(iter(self.concurso.candidatas)))
        jur_var.set(next(iter(self.concurso.jurados)))
        tk.Label(v, text="Candidata").pack()
        tk.OptionMenu(v, cand_var, *self.concurso.candidatas.keys()).pack()
        tk.Label(v, text="Jurado").pack()
        tk.OptionMenu(v, jur_var, *self.concurso.jurados.keys()).pack()
        entradas = {}
        for label in ["Cultura (0-10)", "Proyección (0-10)", "Entrevista (0-10)"]:
            tk.Label(v, text=label).pack(); entradas[label] = tk.Entry(v); entradas[label].pack()
        def guardar():
            try:
                c = float(entradas["Cultura (0-10)"].get())
                p = float(entradas["Proyección (0-10)"].get())
                e = float(entradas["Entrevista (0-10)"].get())
            except:
                messagebox.showerror("Error", "Ingrese números válidos")
                return
            msg = self.concurso.registrar_calificacion(cand_var.get(), jur_var.get(), c, p, e)
            messagebox.showinfo("Resultado", msg)
            v.destroy()
        tk.Button(v, text="Registrar", command=guardar).pack(pady=5)

    def mostrar_ranking(self):
        self.texto.config(state="normal")
        self.texto.delete("1.0", tk.END)
        self.texto.insert(tk.END, self.concurso.ranking())
        self.texto.config(state="disabled")

    def guardar(self):
        archivo = filedialog.asksaveasfilename(defaultextension=".txt")
        if archivo:
            self.concurso.guardar(archivo)
            messagebox.showinfo("Éxito", "Datos guardados")

    def cargar(self):
        archivo = filedialog.askopenfilename()
        if archivo:
            self.concurso.cargar(archivo)
            messagebox.showinfo("Éxito", "Datos cargados")


if __name__ == "__main__":
    ConcursoApp()
