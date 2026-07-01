# Platform Diagram

```mermaid
flowchart LR
    subgraph USERS["USERS"]
        USERS_id["id PK"]
    end

    subgraph TENANTS["TENANTS"]
        TENANTS_id["id PK"]
        TENANTS_tenant_admin_group_id["tenant_admin_group_id FK"]
        TENANTS_tenant_users_group_id["tenant_users_group_id FK"]
    end

    subgraph USER_GROUPS["USER_GROUPS"]
        USER_GROUPS_id["id PK"]
        USER_GROUPS_tenant_id["tenant_id FK"]
    end

    subgraph USER_GROUP_MEMBERSHIPS["USER_GROUP_MEMBERSHIPS"]
        USER_GROUP_MEMBERSHIPS_id["id PK"]
        USER_GROUP_MEMBERSHIPS_tenant_id["tenant_id FK"]
        USER_GROUP_MEMBERSHIPS_user_id["user_id FK"]
        USER_GROUP_MEMBERSHIPS_user_group_id["user_group_id FK"]
    end

    subgraph WORKSPACES["WORKSPACES"]
        WORKSPACES_id["id PK"]
        WORKSPACES_tenant_id["tenant_id FK"]
    end

    TENANTS_tenant_admin_group_id --> USER_GROUPS_id
    TENANTS_tenant_users_group_id --> USER_GROUPS_id
    USER_GROUPS_tenant_id --> TENANTS_id
    USER_GROUP_MEMBERSHIPS_tenant_id --> TENANTS_id
    USER_GROUP_MEMBERSHIPS_user_id --> USERS_id
    USER_GROUP_MEMBERSHIPS_user_group_id --> USER_GROUPS_id
    WORKSPACES_tenant_id --> TENANTS_id
```
