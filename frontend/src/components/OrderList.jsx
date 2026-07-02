function OrderList({
  orders = [],
  users = [],
  vehicles = [],
  services = [],
  title = "Ordens de servico",
  onDeleteOrder,
  onUpdateOrderStatus,
}) {
  function getUserName(userId) {
    const user = users.find((user) => user.user_id === userId);
    return user ? user.name : userId;
  }

  function getVehicleLabel(vehiclePlate) {
    const vehicle = vehicles.find((vehicle) => vehicle.plate === vehiclePlate);
    return vehicle ? `${vehicle.model} - ${vehicle.plate}` : vehiclePlate;
  }

  function getServiceNames(serviceIds = []) {
    return serviceIds.map((serviceId) => {
      const service = services.find(
        (service) => service.service_id === serviceId
      );

      return service ? service.name : serviceId;
    });
  }

  return (
    <section className="card">
      <div className="list-heading">
        <div>
          <h2>{title}</h2>
        </div>
        <span className="count-badge">{orders.length}</span>
      </div>

      {orders.length === 0 ? (
        <p>Nenhuma ordem encontrada.</p>
      ) : (
        <ul className="user-list">
          {orders.map((order) => {
            const status = order.status || "Aberta";
            const isCanceled = status === "Cancelada";
            const isCompleted = status === "Concluida";

            return (
              <li key={order.order_id} className="user-item">
                <div>
                  <strong>
                    Ordem #
                    {order.order_id.slice(0, 8)}
                  </strong>
                  <span className={`status-badge status-${status.toLowerCase()}`}>
                    {status}
                  </span>
                </div>

                <span>{getUserName(order.user_id)}</span>
                <span>{getVehicleLabel(order.vehicle_plate)}</span>
                <strong>R$ {Number(order.total_brl).toFixed(2)}</strong>
                <span>{getServiceNames(order.service_ids).join(", ")}</span>

                <div className="button-row">
                  {!isCanceled && !isCompleted && (
                    <>
                      <button
                        type="button"
                        className="complete-button"
                        onClick={() =>
                          onUpdateOrderStatus(order.order_id, "Concluida")
                        }
                      >
                        Concluir
                      </button>

                      <button
                        type="button"
                        className="cancel-button"
                        onClick={() =>
                          onUpdateOrderStatus(order.order_id, "Cancelada")
                        }
                      >
                        Cancelar
                      </button>
                    </>
                  )}

                  {onDeleteOrder && (
                    <button
                      type="button"
                      className="delete-button"
                      onClick={() => onDeleteOrder(order.order_id)}
                    >
                      Excluir ordem
                    </button>
                  )}
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}

export default OrderList;
