import { useEffect, useMemo, useState } from "react";

import UserForm from "./components/UserForm";
import UserList from "./components/UserList";

import ServiceForm from "./components/ServiceForm";
import ServiceList from "./components/ServiceList";

import VehicleForm from "./components/VehicleForm";
import VehicleList from "./components/VehicleList";

import OrderForm from "./components/OrderForm";
import OrderList from "./components/OrderList";

import "./App.css";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const API_CONNECTION_ERROR =
  "Nao foi possivel conectar ao servidor. Verifique se o backend esta ativo e tente novamente.";

const pages = [
  { id: "dashboard", label: "Dashboard", icon: "⌂" },
  { id: "users", label: "Usuarios", icon: "U", adminOnly: true },
  { id: "services", label: "Servicos", icon: "S", adminOnly: true },
  { id: "vehicles", label: "Veiculos", icon: "V", adminOnly: true },
  { id: "orders", label: "Ordens", icon: "O" },
];

function App() {
  const [activePage, setActivePage] = useState("dashboard");
  const [authReady, setAuthReady] = useState(false);
  const [authUser, setAuthUser] = useState(null);
  const [authToken, setAuthToken] = useState("");
  const [authMode, setAuthMode] = useState("login");
  const [loginMessage, setLoginMessage] = useState("");
  const [users, setUsers] = useState([]);
  const [services, setServices] = useState([]);
  const [vehicles, setVehicles] = useState([]);
  const [orders, setOrders] = useState([]);

  const [editingUserId, setEditingUserId] = useState(null);
  const [editingServiceId, setEditingServiceId] = useState(null);
  const [editingVehiclePlate, setEditingVehiclePlate] = useState(null);

  const [userForm, setUserForm] = useState({
    name: "",
    birth_date: "",
    email: "",
    cpf: "",
  });

  const [serviceForm, setServiceForm] = useState({
    name: "",
    price_brl: "",
  });

  const [vehicleForm, setVehicleForm] = useState({
    user_id: "",
    plate: "",
    model: "",
    color: "",
  });

  const [orderForm, setOrderForm] = useState({
    user_id: "",
    vehicle_plate: "",
    service_ids: [],
  });

  const [loginForm, setLoginForm] = useState({
    login: "",
    password: "",
    role: "funcionario",
  });

  const [registerForm, setRegisterForm] = useState({
    name: "",
    birth_date: "",
    email: "",
    cpf: "",
    login: "",
    password: "",
    role: "funcionario",
    admin_token: "",
  });

  const [userMessage, setUserMessage] = useState("");
  const [serviceMessage, setServiceMessage] = useState("");
  const [vehicleMessage, setVehicleMessage] = useState("");
  const [orderMessage, setOrderMessage] = useState("");

  const dashboard = useMemo(() => {
    const billableOrders = orders.filter(
      (order) => (order.status || "Aberta") !== "Cancelada"
    );

    const totalRevenue = billableOrders.reduce((sum, order) => {
      return sum + Number(order.total_brl || 0);
    }, 0);

    const serviceSales = new Map();

    billableOrders.forEach((order) => {
      (order.service_ids || []).forEach((serviceId) => {
        serviceSales.set(serviceId, (serviceSales.get(serviceId) || 0) + 1);
      });
    });

    let topServiceId = null;
    let topServiceCount = 0;

    serviceSales.forEach((count, serviceId) => {
      if (count > topServiceCount) {
        topServiceId = serviceId;
        topServiceCount = count;
      }
    });

    const topService = services.find(
      (service) => service.service_id === topServiceId
    );

    return {
      totalRevenue,
      orderCount: orders.length,
      customerCount: users.length,
      topServiceName: topService ? topService.name : "Sem vendas",
      topServiceCount,
      openOrders: orders.filter((order) => (order.status || "Aberta") === "Aberta")
        .length,
      completedOrders: orders.filter((order) => order.status === "Concluida")
        .length,
      canceledOrders: orders.filter((order) => order.status === "Cancelada")
        .length,
    };
  }, [orders, services, users]);

  const isAdmin = authUser?.role === "admin";
  const availablePages = pages.filter((page) => !page.adminOnly || isAdmin);
  const effectiveActivePage = availablePages.some(
    (page) => page.id === activePage
  )
    ? activePage
    : "dashboard";

  async function readApiMessage(response, fallback) {
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || data.message || fallback);
    }

    return data;
  }

  function authHeaders() {
    return {
      "Content-Type": "application/json",
      Authorization: `Bearer ${authToken}`,
    };
  }

  async function loadUsers() {
    try {
      const response = await fetch(`${API_URL}/users`, {
        headers: authHeaders(),
      });
      const data = await response.json();
      setUsers(data);
    } catch {
      setUsers([]);
      setUserMessage("API indisponivel. Inicie o backend em http://127.0.0.1:8000.");
    }
  }

  async function loadServices() {
    try {
      const response = await fetch(`${API_URL}/services`, {
        headers: authHeaders(),
      });
      const data = await response.json();
      setServices(data);
    } catch {
      setServices([]);
      setServiceMessage("API indisponivel. Inicie o backend em http://127.0.0.1:8000.");
    }
  }

  async function loadVehicles() {
    try {
      const response = await fetch(`${API_URL}/vehicles`, {
        headers: authHeaders(),
      });
      const data = await response.json();
      setVehicles(data);
    } catch {
      setVehicles([]);
      setVehicleMessage("API indisponivel. Inicie o backend em http://127.0.0.1:8000.");
    }
  }

  async function loadOrders() {
    try {
      const response = await fetch(`${API_URL}/orders`, {
        headers: authHeaders(),
      });
      const data = await response.json();

      const sortedOrders = data.sort((a, b) => {
        return new Date(b.created_at) - new Date(a.created_at);
      });

      setOrders(sortedOrders);
    } catch {
      setOrders([]);
      setOrderMessage("API indisponivel. Inicie o backend em http://127.0.0.1:8000.");
    }
  }

  useEffect(() => {
    async function restoreSession() {
      const savedToken = localStorage.getItem("carwash_token");

      if (!savedToken) {
        setAuthReady(true);
        return;
      }

      try {
        const response = await fetch(`${API_URL}/auth/me`, {
          headers: {
            Authorization: `Bearer ${savedToken}`,
          },
        });
        const data = await readApiMessage(response, "Sessao expirada.");
        setAuthToken(savedToken);
        setAuthUser(data.user || { user_id: data.user_id });
      } catch {
        localStorage.removeItem("carwash_token");
        setAuthUser(null);
      } finally {
        setAuthReady(true);
      }
    }

    restoreSession();
  }, []);

  useEffect(() => {
    if (!authUser) {
      return;
    }

    let cancelled = false;
    const headers = {
      "Content-Type": "application/json",
      Authorization: `Bearer ${authToken}`,
    };

    const loadResource = (path, onSuccess, onFailure) =>
      fetch(`${API_URL}${path}`, { headers })
        .then((response) => response.json())
        .then((data) => {
          if (!cancelled) {
            onSuccess(data);
          }
        })
        .catch(() => {
          if (!cancelled) {
            onFailure();
          }
        });

    const requests = [
      loadResource("/users", setUsers, () => {
        setUsers([]);
        setUserMessage(
          "API indisponivel. Inicie o backend em http://127.0.0.1:8000."
        );
      }),
      loadResource("/services", setServices, () => {
        setServices([]);
        setServiceMessage(
          "API indisponivel. Inicie o backend em http://127.0.0.1:8000."
        );
      }),
      loadResource("/vehicles", setVehicles, () => {
        setVehicles([]);
        setVehicleMessage(
          "API indisponivel. Inicie o backend em http://127.0.0.1:8000."
        );
      }),
      loadResource(
        "/orders",
        (data) => {
          const sortedOrders = [...data].sort((a, b) => {
            return new Date(b.created_at) - new Date(a.created_at);
          });
          setOrders(sortedOrders);
        },
        () => {
          setOrders([]);
          setOrderMessage(
            "API indisponivel. Inicie o backend em http://127.0.0.1:8000."
          );
        }
      ),
    ];

    void Promise.all(requests);

    return () => {
      cancelled = true;
    };
  }, [authToken, authUser]);

  function handleLoginChange(event) {
    const { name, value } = event.target;
    setLoginForm({ ...loginForm, [name]: value });
  }

  function handleRegisterChange(event) {
    const { name, value } = event.target;
    setRegisterForm({ ...registerForm, [name]: value });
  }

  async function handleLoginSubmit(event) {
    event.preventDefault();
    setLoginMessage("");

    try {
      const response = await fetch(`${API_URL}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(loginForm),
      });

      const data = await readApiMessage(response, "Erro ao fazer login.");
      localStorage.setItem("carwash_token", data.token);
      setAuthToken(data.token);
      setAuthUser(data.user || { user_id: data.user_id });
      setLoginForm({ login: "", password: "" });
    } catch (error) {
      setLoginMessage(
        error instanceof TypeError
          ? API_CONNECTION_ERROR
          : error.message || "Erro ao fazer login."
      );
    }
  }

  async function handleRegisterSubmit(event) {
    event.preventDefault();
    setLoginMessage("");

    try {
      const response = await fetch(`${API_URL}/auth/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(registerForm),
      });

      const data = await readApiMessage(response, "Erro ao criar conta.");
      localStorage.setItem("carwash_token", data.token);
      setAuthToken(data.token);
      setAuthUser(data.user || { user_id: data.user_id });
      setRegisterForm({
        name: "",
        birth_date: "",
        email: "",
        cpf: "",
        login: "",
        password: "",
        role: "funcionario",
        admin_token: "",
      });
    } catch (error) {
      setLoginMessage(
        error instanceof TypeError
          ? API_CONNECTION_ERROR
          : error.message || "Erro ao criar conta."
      );
    }
  }

  function handleLogout() {
    localStorage.removeItem("carwash_token");
    setAuthToken("");
    setAuthUser(null);
    setActivePage("dashboard");
    setUsers([]);
    setServices([]);
    setVehicles([]);
    setOrders([]);
  }

  function handleUserChange(event) {
    const { name, value } = event.target;
    setUserForm({ ...userForm, [name]: value });
  }

  function handleServiceChange(event) {
    const { name, value } = event.target;
    setServiceForm({ ...serviceForm, [name]: value });
  }

  function handleVehicleChange(event) {
    const { name, value } = event.target;
    setVehicleForm({ ...vehicleForm, [name]: value });
  }

  function handleOrderChange(event) {
    const { name, value } = event.target;

    setOrderForm({
      ...orderForm,
      [name]: value,
      ...(name === "user_id" ? { vehicle_plate: "" } : {}),
    });
  }

  function handleServiceToggle(serviceId) {
    const alreadySelected = orderForm.service_ids.includes(serviceId);

    setOrderForm({
      ...orderForm,
      service_ids: alreadySelected
        ? orderForm.service_ids.filter((id) => id !== serviceId)
        : [...orderForm.service_ids, serviceId],
    });
  }

  async function handleUserSubmit(event) {
    event.preventDefault();

    try {
      if (editingUserId) {
        const response = await fetch(`${API_URL}/users/${editingUserId}`, {
          method: "PUT",
          headers: authHeaders(),
          body: JSON.stringify({
            name: userForm.name,
            birth_date: userForm.birth_date,
            email: userForm.email,
          }),
        });

        const data = await readApiMessage(response, "Erro ao salvar usuario.");
        setUserMessage(data.message || "Usuario atualizado.");
        setEditingUserId(null);
      } else {
        const response = await fetch(`${API_URL}/users`, {
          method: "POST",
          headers: authHeaders(),
          body: JSON.stringify(userForm),
        });

        const data = await readApiMessage(response, "Erro ao salvar usuario.");
        setUserMessage(data.message || "Usuario cadastrado.");
      }

      setUserForm({ name: "", birth_date: "", email: "", cpf: "" });
      await loadUsers();
    } catch (error) {
      setUserMessage(error.message || "Erro ao salvar usuario.");
    }
  }

  async function handleDeleteUser(userId) {
    const confirmDelete = window.confirm("Deseja realmente excluir este usuario?");

    if (!confirmDelete) {
      return;
    }

    try {
      const response = await fetch(`${API_URL}/users/${userId}`, {
        method: "DELETE",
        headers: authHeaders(),
      });

      const data = await readApiMessage(response, "Erro ao excluir usuario.");
      alert(data.message || "Usuario removido.");
      await loadUsers();
    } catch (error) {
      alert(error.message || "Erro ao excluir usuario.");
    }
  }

  function handleEditUser(user) {
    setEditingUserId(user.user_id);
    setUserForm({
      name: user.name,
      birth_date: user.birth_date,
      email: user.email,
      cpf: user.cpf,
    });
    setActivePage("users");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function handleUndoUser(userId) {
    try {
      const response = await fetch(`${API_URL}/users/${userId}/undo`, {
        method: "POST",
        headers: authHeaders(),
      });

      const data = await readApiMessage(response, "Erro ao desfazer edicao.");
      alert(data.message || "Alteracao desfeita.");
      await loadUsers();
    } catch (error) {
      alert(error.message || "Erro ao desfazer edicao.");
    }
  }

  async function handleServiceSubmit(event) {
    event.preventDefault();

    try {
      const response = await fetch(
        editingServiceId
          ? `${API_URL}/services/${editingServiceId}`
          : `${API_URL}/services`,
        {
          method: editingServiceId ? "PUT" : "POST",
          headers: authHeaders(),
          body: JSON.stringify({
            name: serviceForm.name,
            price_brl: Number(serviceForm.price_brl),
          }),
        }
      );

      const data = await readApiMessage(response, "Erro ao salvar servico.");
      setServiceMessage(data.message || "Servico salvo.");
      setEditingServiceId(null);
      setServiceForm({ name: "", price_brl: "" });
      await loadServices();
    } catch (error) {
      setServiceMessage(error.message || "Erro ao salvar servico.");
    }
  }

  function handleEditService(service) {
    setEditingServiceId(service.service_id);
    setServiceForm({
      name: service.name,
      price_brl: service.price_brl,
    });
    setActivePage("services");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function handleDeleteService(serviceId) {
    const confirmDelete = window.confirm("Deseja realmente excluir este servico?");

    if (!confirmDelete) {
      return;
    }

    try {
      const response = await fetch(`${API_URL}/services/${serviceId}`, {
        method: "DELETE",
        headers: authHeaders(),
      });

      const data = await readApiMessage(response, "Erro ao excluir servico.");
      alert(data.message || "Servico removido.");
      await loadServices();
    } catch (error) {
      alert(error.message || "Erro ao excluir servico.");
    }
  }

  async function handleVehicleSubmit(event) {
    event.preventDefault();

    try {
      const response = await fetch(
        editingVehiclePlate
          ? `${API_URL}/vehicles/${editingVehiclePlate}`
          : `${API_URL}/vehicles`,
        {
          method: editingVehiclePlate ? "PUT" : "POST",
          headers: authHeaders(),
          body: JSON.stringify(
            editingVehiclePlate
              ? {
                  user_id: vehicleForm.user_id,
                  model: vehicleForm.model,
                  color: vehicleForm.color,
                }
              : vehicleForm
          ),
        }
      );

      const data = await readApiMessage(response, "Erro ao salvar veiculo.");
      setVehicleMessage(data.message || "Veiculo salvo.");
      setEditingVehiclePlate(null);
      setVehicleForm({ user_id: "", plate: "", model: "", color: "" });
      await loadVehicles();
    } catch (error) {
      setVehicleMessage(error.message || "Erro ao salvar veiculo.");
    }
  }

  function handleEditVehicle(vehicle) {
    setEditingVehiclePlate(vehicle.plate);
    setVehicleForm({
      user_id: vehicle.owner_user_id,
      plate: vehicle.plate,
      model: vehicle.model,
      color: vehicle.color,
    });
    setActivePage("vehicles");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function handleDeleteVehicle(plate) {
    const confirmDelete = window.confirm("Deseja realmente excluir este veiculo?");

    if (!confirmDelete) {
      return;
    }

    try {
      const response = await fetch(`${API_URL}/vehicles/${plate}`, {
        method: "DELETE",
        headers: authHeaders(),
      });

      const data = await readApiMessage(response, "Erro ao excluir veiculo.");
      alert(data.message || "Veiculo removido.");
      await loadVehicles();
    } catch (error) {
      alert(error.message || "Erro ao excluir veiculo.");
    }
  }

  async function handleOrderSubmit(event) {
    event.preventDefault();

    if (!orderForm.user_id) {
      setOrderMessage("Selecione um usuario.");
      return;
    }

    if (!orderForm.vehicle_plate) {
      setOrderMessage("Selecione um veiculo.");
      return;
    }

    if (orderForm.service_ids.length === 0) {
      setOrderMessage("Selecione pelo menos um servico.");
      return;
    }

    try {
      const response = await fetch(`${API_URL}/orders`, {
        method: "POST",
        headers: authHeaders(),
        body: JSON.stringify(orderForm),
      });

      const data = await readApiMessage(response, "Erro ao criar ordem.");
      setOrderMessage(data.message || "Ordem criada.");
      setOrderForm({ user_id: "", vehicle_plate: "", service_ids: [] });
      await loadOrders();
    } catch (error) {
      setOrderMessage(error.message || "Erro ao criar ordem.");
    }
  }

  async function handleDeleteOrder(orderId) {
    const confirmDelete = window.confirm(
      "Deseja realmente excluir esta ordem de servico?"
    );

    if (!confirmDelete) {
      return;
    }

    try {
      const response = await fetch(`${API_URL}/orders/${orderId}`, {
        method: "DELETE",
        headers: authHeaders(),
      });

      const data = await readApiMessage(response, "Erro ao excluir ordem.");
      alert(data.message || "Ordem removida.");
      await loadOrders();
    } catch (error) {
      alert(error.message || "Erro ao excluir ordem.");
    }
  }

  async function handleUpdateOrderStatus(orderId, status) {
    try {
      const response = await fetch(`${API_URL}/orders/${orderId}/status`, {
        method: "PATCH",
        headers: authHeaders(),
        body: JSON.stringify({ status }),
      });

      const data = await readApiMessage(response, "Erro ao atualizar ordem.");
      setOrderMessage(data.message || "Ordem atualizada.");
      await loadOrders();
    } catch (error) {
      setOrderMessage(error.message || "Erro ao atualizar ordem.");
    }
  }

  function renderDashboard() {
    return (
      <div className="page-stack">
        <section className="summary-grid">
          <article className="summary-card summary-primary">
            <div className="summary-card-heading">
              <span>Total faturado</span>
              <span className="summary-icon">R$</span>
            </div>
            <strong>
              {dashboard.totalRevenue.toLocaleString("pt-BR", {
                style: "currency",
                currency: "BRL",
              })}
            </strong>
          </article>

          <article className="summary-card">
            <div className="summary-card-heading">
              <span>Ordens</span>
              <span className="summary-icon">OS</span>
            </div>
            <strong>{dashboard.orderCount}</strong>
          </article>

          <article className="summary-card">
            <div className="summary-card-heading">
              <span>Clientes</span>
              <span className="summary-icon">CL</span>
            </div>
            <strong>{dashboard.customerCount}</strong>
          </article>

          <article className="summary-card">
            <div className="summary-card-heading">
              <span>Servico mais vendido</span>
              <span className="summary-icon">TOP</span>
            </div>
            <strong>{dashboard.topServiceName}</strong>
            <small>{dashboard.topServiceCount} venda(s)</small>
          </article>
        </section>

        <section className="panel">
          <div className="section-heading">
            <div>
              <h2>Resumo operacional</h2>
              <p>Status das ordens registradas no sistema.</p>
            </div>
          </div>

          <div className="status-overview">
            <div>
              <span>Abertas</span>
              <strong>{dashboard.openOrders}</strong>
            </div>
            <div>
              <span>Concluidas</span>
              <strong>{dashboard.completedOrders}</strong>
            </div>
            <div>
              <span>Canceladas</span>
              <strong>{dashboard.canceledOrders}</strong>
            </div>
          </div>
        </section>

        <OrderList
          orders={orders.slice(0, 4)}
          users={users}
          vehicles={vehicles}
          services={services}
          title="Ordens recentes"
          onDeleteOrder={isAdmin ? handleDeleteOrder : null}
          onUpdateOrderStatus={handleUpdateOrderStatus}
        />
      </div>
    );
  }

  function renderPage() {
    if (effectiveActivePage === "dashboard") {
      return renderDashboard();
    }

    if (effectiveActivePage === "users") {
      return (
        <div className="page-grid">
          <UserForm
            form={userForm}
            message={userMessage}
            onChange={handleUserChange}
            onSubmit={handleUserSubmit}
          />
          <UserList
            users={users}
            onDeleteUser={handleDeleteUser}
            onEditUser={handleEditUser}
            onUndoUser={handleUndoUser}
          />
        </div>
      );
    }

    if (effectiveActivePage === "services") {
      return (
        <div className="page-grid">
          <ServiceForm
            serviceForm={serviceForm}
            serviceMessage={serviceMessage}
            isEditing={Boolean(editingServiceId)}
            onChange={handleServiceChange}
            onSubmit={handleServiceSubmit}
          />
          <ServiceList
            services={services}
            onDeleteService={handleDeleteService}
            onEditService={handleEditService}
          />
        </div>
      );
    }

    if (effectiveActivePage === "vehicles") {
      return (
        <div className="page-grid">
          <VehicleForm
            vehicleForm={vehicleForm}
            users={users}
            vehicleMessage={vehicleMessage}
            isEditing={Boolean(editingVehiclePlate)}
            onChange={handleVehicleChange}
            onSubmit={handleVehicleSubmit}
          />
          <VehicleList
            vehicles={vehicles}
            onEditVehicle={handleEditVehicle}
            onDeleteVehicle={handleDeleteVehicle}
          />
        </div>
      );
    }

    return (
      <div className="page-grid">
        <OrderForm
          orderForm={orderForm}
          users={users}
          vehicles={vehicles}
          services={services}
          orderMessage={orderMessage}
          onChange={handleOrderChange}
          onServiceToggle={handleServiceToggle}
          onSubmit={handleOrderSubmit}
        />
        <OrderList
          orders={orders}
          users={users}
          vehicles={vehicles}
          services={services}
          onDeleteOrder={isAdmin ? handleDeleteOrder : null}
          onUpdateOrderStatus={handleUpdateOrderStatus}
        />
      </div>
    );
  }

  function renderAuthPage() {
    const isLogin = authMode === "login";

    return (
      <main className="auth-page">
        <section className="auth-card">
          <div className="auth-brand">
            <span className="brand-mark">CW</span>
            <div>
              <strong>CarWash</strong>
              <small>Gestao simples para sua operacao</small>
            </div>
          </div>
          <div className="auth-intro">
            <span>Bem-vindo</span>
            <h1>Entre no seu painel</h1>
            <p>Acompanhe clientes, veiculos e ordens em um so lugar.</p>
          </div>

          <div className="auth-tabs">
            <button
              type="button"
              className={isLogin ? "active" : ""}
              onClick={() => {
                setAuthMode("login");
                setLoginMessage("");
              }}
            >
              Login
            </button>
            <button
              type="button"
              className={!isLogin ? "active" : ""}
              onClick={() => {
                setAuthMode("register");
                setLoginMessage("");
              }}
            >
              Criar conta
            </button>
          </div>

          {isLogin ? (
            <form className="form" onSubmit={handleLoginSubmit}>
              <input
                name="login"
                placeholder="Login"
                value={loginForm.login}
                onChange={handleLoginChange}
                required
              />
              <input
                name="password"
                type="password"
                placeholder="Senha"
                value={loginForm.password}
                onChange={handleLoginChange}
                required
              />
              <button type="submit">Entrar</button>
            </form>
          ) : (
            <form className="form" onSubmit={handleRegisterSubmit}>
              <input
                name="name"
                placeholder="Nome"
                value={registerForm.name}
                onChange={handleRegisterChange}
                required
              />
              <input
                name="birth_date"
                placeholder="Data de nascimento"
                value={registerForm.birth_date}
                onChange={handleRegisterChange}
                required
              />
              <input
                name="email"
                placeholder="E-mail"
                value={registerForm.email}
                onChange={handleRegisterChange}
                required
              />
              <input
                name="cpf"
                placeholder="CPF"
                value={registerForm.cpf}
                onChange={handleRegisterChange}
                required
              />
              <input
                name="login"
                placeholder="Login"
                value={registerForm.login}
                onChange={handleRegisterChange}
                required
              />
              <input
                name="password"
                type="password"
                placeholder="Senha"
                value={registerForm.password}
                onChange={handleRegisterChange}
                required
              />
              <select
                name="role"
                value={registerForm.role}
                onChange={handleRegisterChange}
                required
              >
                <option value="funcionario">Funcionario</option>
                <option value="admin">Admin</option>
              </select>
              {registerForm.role === "admin" && (
                <input
                  name="admin_token"
                  type="password"
                  inputMode="numeric"
                  placeholder="Token de administrador"
                  value={registerForm.admin_token}
                  onChange={handleRegisterChange}
                  required
                />
              )}
              <button type="submit">Criar conta</button>
            </form>
          )}

          {loginMessage && <p className="message">{loginMessage}</p>}
        </section>
      </main>
    );
  }

  const currentPage = availablePages.find(
    (page) => page.id === effectiveActivePage
  );

  if (!authReady) {
    return (
      <main className="auth-page">
        <section className="auth-card">
          <div className="auth-brand">
            <span className="brand-mark">CW</span>
            <div>
              <strong>CarWash</strong>
              <small>Carregando sessao</small>
            </div>
          </div>
        </section>
      </main>
    );
  }

  if (!authUser) {
    return renderAuthPage();
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark">CW</span>
          <div>
            <strong>CarWash</strong>
            <small>Gestao operacional</small>
          </div>
        </div>

        <nav className="side-nav" aria-label="Navegacao principal">
          {availablePages.map((page) => (
            <button
              key={page.id}
              className={effectiveActivePage === page.id ? "active" : ""}
              onClick={() => setActivePage(page.id)}
              type="button"
            >
              <span className="nav-icon" aria-hidden="true">
                {page.icon}
              </span>
              <span>{page.label}</span>
            </button>
          ))}
        </nav>
        <div className="sidebar-footer">
          <span className="online-dot" />
          Sistema operacional
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div>
            <span className="eyebrow">Painel administrativo</span>
            <h1>{currentPage?.label || "Dashboard"}</h1>
          </div>
          <div className="topbar-meta">
            <div className="user-chip">
              <span className="user-avatar">
                {(authUser.name || "U").charAt(0).toUpperCase()}
              </span>
              <div>
                <strong>{authUser.name || "Sessao ativa"}</strong>
                <small>{isAdmin ? "Administrador" : "Funcionario"}</small>
              </div>
            </div>
            <button type="button" onClick={handleLogout}>
              Sair
            </button>
          </div>
        </header>

        {renderPage()}
      </main>
    </div>
  );
}

export default App;
