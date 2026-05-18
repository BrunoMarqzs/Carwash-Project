function ServiceForm({
  serviceForm,
  serviceMessage,
  isEditing,
  onChange,
  onSubmit,
}) {
  return (
    <section className="card">
      <h2>{isEditing ? "Editar servico" : "Cadastrar servico"}</h2>

      <form onSubmit={onSubmit} className="form">
        <input
          name="name"
          placeholder="Nome do servico"
          value={serviceForm.name}
          onChange={onChange}
          required
        />

        <input
          name="price_brl"
          type="number"
          step="0.01"
          placeholder="Preco"
          value={serviceForm.price_brl}
          onChange={onChange}
          required
        />

        <button type="submit">
          {isEditing ? "Salvar servico" : "Cadastrar servico"}
        </button>
      </form>

      {serviceMessage && <p className="message">{serviceMessage}</p>}
    </section>
  );
}

export default ServiceForm;
