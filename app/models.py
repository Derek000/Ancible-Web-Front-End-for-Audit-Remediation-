from .db import db
from datetime import datetime

class Host(db.Model):
    __tablename__ = "hosts"
    id = db.Column(db.Integer, primary_key=True)
    ip = db.Column(db.String(64), unique=True, nullable=False)
    hostname = db.Column(db.String(128), nullable=True)
    os_family = db.Column(db.String(64), nullable=True)
    os_name = db.Column(db.String(128), nullable=True)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)

# Ports scanning
class PortJob(db.Model):
    __tablename__ = "port_jobs"
    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(32), default="running")
    host_ips = db.Column(db.Text, nullable=False)  # JSON list
    options = db.Column(db.Text, nullable=True)    # JSON tcp/udp/version/timing/host_timeout
    result_ids = db.Column(db.Text, nullable=True) # JSON list

class PortResult(db.Model):
    __tablename__ = "port_results"
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("port_jobs.id", ondelete="SET NULL"))
    host_ip = db.Column(db.String(64), nullable=False)
    status = db.Column(db.String(32), default="pending")
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    finished_at = db.Column(db.DateTime, nullable=True)
    artifact_path = db.Column(db.String(256), nullable=True)
    open_tcp = db.Column(db.Text, nullable=True)   # JSON list
    open_udp = db.Column(db.Text, nullable=True)   # JSON list

class PortProfile(db.Model):
    __tablename__ = "port_profiles"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), unique=True, nullable=False)
    description = db.Column(db.String(256), nullable=True)
    tcp_ports = db.Column(db.String(256), nullable=True)
    udp_ports = db.Column(db.String(256), nullable=True)
    version_probe = db.Column(db.Boolean, default=False)
    timing = db.Column(db.String(4), default="T4")         # T0..T5
    host_timeout = db.Column(db.String(16), default="90s")

# Stubs for future pages (kept minimal to avoid breaking imports if you extend)
class NetworkScan(db.Model):
    __tablename__ = "network_scans"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128))
    cidr = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Credential(db.Model):
    __tablename__ = "credentials"
    id = db.Column(db.Integer, primary_key=True)
    host_ip = db.Column(db.String(64))
    username = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class LockdownRole(db.Model):
    __tablename__ = "lockdown_roles"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), unique=True)
    repo = db.Column(db.String(256))

class AnsibleRun(db.Model):
    __tablename__ = "ansible_runs"
    id = db.Column(db.Integer, primary_key=True)
    host_ip = db.Column(db.String(64))
    mode = db.Column(db.String(32))  # AUDIT or REMEDIATE
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class BulkJob(db.Model):
    __tablename__ = "bulk_jobs"
    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Schedule(db.Model):
    __tablename__ = "schedules"
    id = db.Column(db.Integer, primary_key=True)
    cron = db.Column(db.String(128))
