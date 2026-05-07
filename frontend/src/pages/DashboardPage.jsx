import React, { useState, useEffect } from 'react';
import { getDashboardStats, getActionPlans } from '../api/dashboardApi';
import DashboardCard from '../components/DashboardCard';
import toast from 'react-hot-toast';
import {
  LineChart, Line, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts';

const DashboardPage = () => {
  const [stats, setStats] = useState(null);
  const [actionPlans, setActionPlans] = useState([]);
  const [filters, setFilters] = useState({ department: '', priority: '', status: 'approved' });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, [filters]);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [statsRes, plansRes] = await Promise.all([
        getDashboardStats(),
        getActionPlans(filters),
      ]);
      setStats(statsRes.data);
      setActionPlans(plansRes.data.action_plans || []);
    } catch (error) {
      toast.error('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  if (loading || !stats) {
    return <div className="main-content" style={{ padding: '2rem' }}>Loading...</div>;
  }

  const chartData = [
    { name: 'Pending', value: stats.pending_extraction },
    { name: 'Under Review', value: stats.pending_review },
    { name: 'Approved', value: stats.approved_cases },
  ];

  const COLORS = ['#f59e0b', '#3b82f6', '#10b981'];

  return (
    <div className="main-content" style={{ padding: '2rem' }}>
      <div className="page-header">
        <h1>Dashboard</h1>
        <p>Overview of court judgment processing and action plans</p>
      </div>

      {/* Stats Row */}
      <div className="grid grid-4" style={{ marginBottom: '2rem' }}>
        <DashboardCard
          title="Total Cases"
          value={stats.total_cases}
          icon="📋"
          color="primary"
        />
        <DashboardCard
          title="Pending Review"
          value={stats.pending_review}
          subtitle="Awaiting verification"
          icon="⏳"
          color="warning"
        />
        <DashboardCard
          title="Critical Actions"
          value={stats.critical_actions_due}
          subtitle="Due within 7 days"
          icon="🔥"
          color="danger"
        />
        <DashboardCard
          title="Compliance Rate"
          value={`${stats.compliance_rate}%`}
          icon="✓"
          color="success"
        />
      </div>

      {/* Charts */}
      <div className="grid grid-2" style={{ marginBottom: '2rem' }}>
        <div className="card">
          <h3 style={{ marginBottom: '1rem' }}>Case Status Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={chartData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, value }) => `${name}: ${value}`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {COLORS.map((color, index) => (
                  <Cell key={`cell-${index}`} fill={color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="card">
          <h3 style={{ marginBottom: '1rem' }}>Action Plans by Priority</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="value" fill="#1a3a5c" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Filters */}
      <div className="card" style={{ marginBottom: '2rem' }}>
        <h3 style={{ marginBottom: '1rem' }}>Filters</h3>
        <div className="grid grid-3">
          <div className="form-group">
            <label>Department</label>
            <select
              value={filters.department}
              onChange={(e) => setFilters({ ...filters, department: e.target.value })}
            >
              <option value="">All Departments</option>
              <option value="State">State Government</option>
              <option value="Ministry">Ministry</option>
              <option value="Police">Police Department</option>
            </select>
          </div>
          <div className="form-group">
            <label>Priority</label>
            <select
              value={filters.priority}
              onChange={(e) => setFilters({ ...filters, priority: e.target.value })}
            >
              <option value="">All Priorities</option>
              <option value="critical">Critical</option>
              <option value="high">High</option>
              <option value="medium">Medium</option>
              <option value="low">Low</option>
            </select>
          </div>
          <div className="form-group">
            <label>Status</label>
            <select
              value={filters.status}
              onChange={(e) => setFilters({ ...filters, status: e.target.value })}
            >
              <option value="approved">Approved</option>
              <option value="pending">Pending</option>
              <option value="rejected">Rejected</option>
            </select>
          </div>
        </div>
      </div>

      {/* Action Plans Table */}
      <div className="card">
        <h3 style={{ marginBottom: '1rem' }}>Upcoming Deadlines</h3>
        {actionPlans.length === 0 ? (
          <p className="text-muted" style={{ textAlign: 'center', padding: '2rem' }}>
            No action plans found
          </p>
        ) : (
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Case Number</th>
                  <th>Action Required</th>
                  <th>Department</th>
                  <th>Priority</th>
                  <th>Deadline</th>
                  <th>Days Left</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {actionPlans.map((plan) => (
                  <tr key={plan.id}>
                    <td className="font-semibold">{plan.case_record_id.substring(0, 8)}</td>
                    <td>{plan.action_description.substring(0, 30)}...</td>
                    <td>
                      {plan.action_description.substring(0, 30)}...
                      {plan.source_page && (
                        <span style={{ marginLeft: '0.5rem' }} className="badge badge-pending">Source: Pg {plan.source_page}</span>
                      )}
                    </td>
                    <td>{plan.responsible_department}</td>
                    <td>
                      <span className={`badge badge-${plan.priority}`}>
                        {plan.priority.toUpperCase()}
                      </span>
                    </td>
                    <td>{plan.deadline_date || 'Not set'}</td>
                    <td style={{ color: plan.is_overdue ? 'var(--danger)' : plan.days_remaining < 7 ? 'var(--warning)' : 'inherit' }}>
                      {plan.days_remaining !== null ? `${plan.days_remaining} days` : '-'}
                    </td>
                    <td>
                      <span className={`badge badge-${plan.verification_status}`}>
                        {plan.verification_status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

export default DashboardPage;
