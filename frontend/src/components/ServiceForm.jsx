function ServiceForm({
  serviceForm,
  serviceMessage,
  isEditing,
  isSubmitting,
  onChange,
  onSubmit,
}) {
  return (
    <section className="card">
      <div className="card-heading">
        <h2>{isEditing ? "Editar servico" : "Cadastrar servico"}</h2>
      </div>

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

        <button type="submit" disabled={isSubmitting}>
          {isSubmitting ? "Salvando..." : isEditing ? "Salvar" : "Cadastrar"}
        </button>
      </form>

      {serviceMessage && <p className="message">{serviceMessage}</p>}
    </section>
  );
}

export default ServiceForm;
