import java.util.List;

/**
 * Parte 2: Clase Proceso.
 * Cada proceso tiene un ID unico, un estado (activo/inactivo)
 * y una funcion para enviar mensajes a otros procesos.
 */
public class Proceso {
    private final int id;
    private boolean activo;
    private boolean enEleccion;   // evita que un proceso inicie dos elecciones a la vez
    private int coordinador;      // ID del coordinador que este proceso conoce

    public Proceso(int id) {
        this.id = id;
        this.activo = true;
        this.enEleccion = false;
        this.coordinador = -1;
    }

    public int getId() { return id; }
    public boolean isActivo() { return activo; }
    public void setActivo(boolean activo) { this.activo = activo; }
    public int getCoordinador() { return coordinador; }
    public void setCoordinador(int coordinador) { this.coordinador = coordinador; }

    /**
     * Envia un mensaje (ELECTION, OK o COORDINATOR) a otro proceso.
     * Devuelve true si el destino esta activo y recibe el mensaje.
     */
    public boolean enviarMensaje(Proceso destino, String tipo, Registro registro) {
        registro.anotar(this, destino, tipo);
        return destino.isActivo();
    }

    /**
     * Parte 3: procedimiento de eleccion del Algoritmo Bully.
     */
    public void iniciarEleccion(List<Proceso> procesos, Registro registro) {
        if (!activo || enEleccion) return;
        enEleccion = true;
        registro.evento("P" + id + " inicia una eleccion");

        boolean alguienRespondio = false;

        // 1. Envia ELECTION a todos los procesos con ID superior
        for (Proceso p : procesos) {
            if (p.getId() > id) {
                boolean recibido = enviarMensaje(p, "ELECTION", registro);
                if (recibido) {
                    // 2. Los procesos activos responden OK
                    p.enviarMensaje(this, "OK", registro);
                    alguienRespondio = true;
                } else {
                    registro.evento("  P" + p.getId() + " no responde (timeout)");
                }
            }
        }

        if (alguienRespondio) {
            // 3. Un proceso con ID mayor tomara el control: cada uno que respondio
            //    OK inicia su propia eleccion (en orden de ID)
            for (Proceso p : procesos) {
                if (p.getId() > id && p.isActivo()) {
                    p.iniciarEleccion(procesos, registro);
                }
            }
        } else {
            // 4. Nadie con ID mayor respondio: este proceso es el nuevo coordinador
            anunciarCoordinador(procesos, registro);
        }
    }

    private void anunciarCoordinador(List<Proceso> procesos, Registro registro) {
        coordinador = id;
        registro.evento("P" + id + " se proclama COORDINADOR");
        for (Proceso p : procesos) {
            if (p.getId() != id && p.isActivo()) {
                enviarMensaje(p, "COORDINATOR", registro);
                p.setCoordinador(id);
            }
        }
    }

    public void reiniciarEleccion() { enEleccion = false; }

    @Override
    public String toString() {
        return "P" + id + " [" + (activo ? "ACTIVO" : "INACTIVO") + "]";
    }
}
