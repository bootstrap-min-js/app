use serde::{Deserialize, Serialize};
use tauri::State;
use std::sync::Arc;
use tokio::sync::Mutex;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Subscription {
    pub id: String,
    pub mac_address: String,
    pub account_name: String,
    pub phone: String,
    pub start_date: String,
    pub end_date: String,
    pub duration_days: i32,
    pub status: String,
    pub created_at: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AdminLogin {
    pub username: String,
    pub password: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CreateSubscriptionRequest {
    pub mac_address: String,
    pub account_name: String,
    pub phone: String,
    pub duration_days: i32,
}

#[derive(Default)]
pub struct AppState {
    pub api_url: String,
    pub is_authenticated: Mutex<bool>,
}

#[tauri::command]
async fn admin_login(
    login: AdminLogin,
    state: State<'_, Arc<AppState>>,
) -> Result<bool, String> {
    let client = reqwest::Client::new();
    
    // In production, replace with actual admin login endpoint
    let response = client
        .post(format!("{}/admin/login", state.api_url))
        .json(&login)
        .send()
        .await
        .map_err(|e| format!("Failed to connect to API: {}", e))?;

    if response.status().is_success() {
        *state.is_authenticated.lock().await = true;
        Ok(true)
    } else {
        Err("Invalid credentials".to_string())
    }
}

#[tauri::command]
async fn get_all_subscriptions(
    state: State<'_, Arc<AppState>>,
) -> Result<Vec<Subscription>, String> {
    let client = reqwest::Client::new();
    
    let response = client
        .get(format!("{}/admin/subscriptions", state.api_url))
        .send()
        .await
        .map_err(|e| format!("Failed to fetch subscriptions: {}", e))?;

    if response.status().is_success() {
        let subscriptions: Vec<Subscription> = response
            .json()
            .await
            .map_err(|e| format!("Failed to parse response: {}", e))?;
        Ok(subscriptions)
    } else {
        Err("Failed to fetch subscriptions".to_string())
    }
}

#[tauri::command]
async fn search_subscription(
    query: String,
    state: State<'_, Arc<AppState>>,
) -> Result<Vec<Subscription>, String> {
    let client = reqwest::Client::new();
    
    let response = client
        .get(format!("{}/admin/subscriptions/search?q={}", state.api_url, query))
        .send()
        .await
        .map_err(|e| format!("Failed to search: {}", e))?;

    if response.status().is_success() {
        let subscriptions: Vec<Subscription> = response
            .json()
            .await
            .map_err(|e| format!("Failed to parse response: {}", e))?;
        Ok(subscriptions)
    } else {
        Ok(vec![])
    }
}

#[tauri::command]
async fn create_subscription_manual(
    request: CreateSubscriptionRequest,
    state: State<'_, Arc<AppState>>,
) -> Result<Subscription, String> {
    let client = reqwest::Client::new();
    
    let response = client
        .post(format!("{}/admin/subscriptions", state.api_url))
        .json(&request)
        .send()
        .await
        .map_err(|e| format!("Failed to create subscription: {}", e))?;

    if response.status().is_success() {
        let subscription: Subscription = response
            .json()
            .await
            .map_err(|e| format!("Failed to parse response: {}", e))?;
        Ok(subscription)
    } else {
        Err("Failed to create subscription".to_string())
    }
}

#[tauri::command]
async fn activate_subscription(
    subscription_id: String,
    state: State<'_, Arc<AppState>>,
) -> Result<Subscription, String> {
    let client = reqwest::Client::new();
    
    let response = client
        .post(format!("{}/admin/subscriptions/{}/activate", state.api_url, subscription_id))
        .send()
        .await
        .map_err(|e| format!("Failed to activate subscription: {}", e))?;

    if response.status().is_success() {
        let subscription: Subscription = response
            .json()
            .await
            .map_err(|e| format!("Failed to parse response: {}", e))?;
        Ok(subscription)
    } else {
        Err("Failed to activate subscription".to_string())
    }
}

#[tauri::command]
async fn deactivate_subscription(
    subscription_id: String,
    state: State<'_, Arc<AppState>>,
) -> Result<Subscription, String> {
    let client = reqwest::Client::new();
    
    let response = client
        .post(format!("{}/admin/subscriptions/{}/deactivate", state.api_url, subscription_id))
        .send()
        .await
        .map_err(|e| format!("Failed to deactivate subscription: {}", e))?;

    if response.status().is_success() {
        let subscription: Subscription = response
            .json()
            .await
            .map_err(|e| format!("Failed to parse response: {}", e))?;
        Ok(subscription)
    } else {
        Err("Failed to deactivate subscription".to_string())
    }
}

#[tauri::command]
async fn extend_subscription(
    subscription_id: String,
    days: i32,
    state: State<'_, Arc<AppState>>,
) -> Result<Subscription, String> {
    let client = reqwest::Client::new();
    
    let response = client
        .post(format!("{}/admin/subscriptions/{}/extend", state.api_url, subscription_id))
        .json(&serde_json::json!({"days": days}))
        .send()
        .await
        .map_err(|e| format!("Failed to extend subscription: {}", e))?;

    if response.status().is_success() {
        let subscription: Subscription = response
            .json()
            .await
            .map_err(|e| format!("Failed to parse response: {}", e))?;
        Ok(subscription)
    } else {
        Err("Failed to extend subscription".to_string())
    }
}

#[tauri::command]
async fn delete_subscription(
    subscription_id: String,
    state: State<'_, Arc<AppState>>,
) -> Result<(), String> {
    let client = reqwest::Client::new();
    
    let response = client
        .delete(format!("{}/admin/subscriptions/{}", state.api_url, subscription_id))
        .send()
        .await
        .map_err(|e| format!("Failed to delete subscription: {}", e))?;

    if response.status().is_success() {
        Ok(())
    } else {
        Err("Failed to delete subscription".to_string())
    }
}

fn main() {
    tauri::Builder::default()
        .manage(Arc::new(AppState {
            api_url: "http://localhost:5000/api".to_string(),
            is_authenticated: Mutex::new(false),
        }))
        .invoke_handler(tauri::generate_handler![
            admin_login,
            get_all_subscriptions,
            search_subscription,
            create_subscription_manual,
            activate_subscription,
            deactivate_subscription,
            extend_subscription,
            delete_subscription
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
