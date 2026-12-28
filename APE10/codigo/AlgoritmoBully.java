import java.util.ArrayList;
import java.util.List;

/**
 * Practica 10 - Algoritmo de Eleccion de Coordinador (Bully)
 * Partes 2, 3 y 4.
 */
public class AlgoritmoBully {

    // Crea una lista de n procesos (P1..Pn) y define a Pn como coordinador
    static List<Proceso> crearProcesos(int n) {
        List<Proceso> procesos = new ArrayList<>();
        for (int i = 1; i <= n; i++) procesos.add(new Proceso(i));
        for (Proceso p : procesos) p.setCoordinador(n);
        return procesos;
    }

    public static void main(String[] args) {
        // ===================== PARTE 2 =====================
        System.out.println("========== PARTE 2: Implementacion basica ==========");
        List<Proceso> procesos = crearProcesos(5);
        for (Proceso p : procesos) System.out.println("  " + p);
        System.out.println("Coordinador inicial: P" + procesos.get(4).getId());

        // ===================== PARTE 3 =====================
        System.out.println();
        System.out.println("========== PARTE 3: Simulacion de falla ==========");
        Proceso p5 = procesos.get(4);
        p5.setActivo(false);
        System.out.println("P5 (coordinador) ha fallado -> " + p5);

        Proceso p2 = procesos.get(1);
        System.out.println("P2 detecta que el coordinador no responde");
        System.out.println();
        System.out.println("Registro de mensajes:");

        Registro registro = new Registro(true);
        long inicio = System.nanoTime();
        p2.iniciarEleccion(procesos, registro);
        long fin = System.nanoTime();

        // ===================== PARTE 4 =====================
        System.out.println();
        System.out.println("========== PARTE 4: Analisis de resultados ==========");
        System.out.println("Mensajes ELECTION    : " + registro.getElection());
        System.out.println("Mensajes OK          : " + registro.getOk());
        System.out.println("Mensajes COORDINATOR : " + registro.getCoordinator());
        System.out.println("TOTAL de mensajes    : " + registro.total());
        System.out.println("Nuevo coordinador    : P" + p2.getCoordinador());
        System.out.printf("Tiempo de convergencia: %.3f ms%n", (fin - inicio) / 1_000_000.0);

        System.out.println();
        System.out.println("Estado final:");
        for (Proceso p : procesos) {
            System.out.println("  " + p + "  coordinador conocido: "
                    + (p.isActivo() ? "P" + p.getCoordinador() : "-"));
        }

        // Comparacion con diferentes numeros de procesos
        System.out.println();
        System.out.println("Comparacion con diferentes numeros de procesos");
        System.out.println("(falla el de mayor ID, detecta P2)");
        System.out.println("  N    | ELECTION | OK    | COORD | TOTAL | Lider | Tiempo (ms)");
        System.out.println("  -----+----------+-------+-------+-------+-------+------------");
        int[] tamanios = {5, 10, 20, 50, 100};
        for (int n : tamanios) {
            List<Proceso> lista = crearProcesos(n);
            lista.get(n - 1).setActivo(false);
            Registro r = new Registro(false);
            long t0 = System.nanoTime();
            lista.get(1).iniciarEleccion(lista, r);
            long t1 = System.nanoTime();
            System.out.printf("  %-4d | %-8d | %-5d | %-5d | %-5d | P%-4d | %.3f%n",
                    n, r.getElection(), r.getOk(), r.getCoordinator(), r.total(),
                    lista.get(1).getCoordinador(), (t1 - t0) / 1_000_000.0);
        }
    }
}
