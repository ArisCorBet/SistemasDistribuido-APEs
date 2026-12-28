/**
 * Práctica 10 - Algoritmo Bully
 * Parte 1: Preparación del entorno
 * Representación de procesos distribuidos mediante objetos.
 */
import java.util.ArrayList;
import java.util.List;

class Proceso {
    private int id;          // Identificador único del proceso
    private boolean activo;  // true = activo, false = inactivo

    public Proceso(int id) {
        this.id = id;
        this.activo = true;  // Todo proceso inicia activo
    }

    public int getId() {
        return id;
    }

    public boolean isActivo() {
        return activo;
    }

    public void setActivo(boolean activo) {
        this.activo = activo;
    }

    @Override
    public String toString() {
        return "P" + id + " [" + (activo ? "ACTIVO" : "INACTIVO") + "]";
    }
}

public class SistemaDistribuido {
    public static void main(String[] args) {
        System.out.println("=== Practica_Bully - Parte 1: Preparacion del entorno ===");
        System.out.println("Java version: " + System.getProperty("java.version"));
        System.out.println();

        // Cada objeto Proceso representa un nodo del sistema distribuido
        List<Proceso> procesos = new ArrayList<>();
        for (int i = 1; i <= 5; i++) {
            procesos.add(new Proceso(i));
        }

        System.out.println("Procesos creados en el sistema:");
        for (Proceso p : procesos) {
            System.out.println("  " + p);
        }

        System.out.println();
        System.out.println("Total de procesos: " + procesos.size());
        System.out.println("Entorno listo para implementar el Algoritmo Bully.");
    }
}
