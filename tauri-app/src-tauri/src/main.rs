// Prevent additional console window on Windows in release, DO NOT REMOVE!!
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use chrono::{DateTime, Utc, Duration as ChronoDuration};
use reqwest::Client;
use serde::{Deserialize, Serialize};
use std::sync::Mutex;
use tauri::Manager;

// API Configuration
const API_BASE_URL: &str = "http://localhost:5000/api";

// Data structures
#[derive(Debug, Clone, Serialize, Deserialize)]
struct AccountInfo {
    account_name: String,
    phone: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
struct SubscriptionResponse {
    is_valid: bool,
    message: String,
    start_date: Option<String>,
    end_date: Option<String>,
    days_remaining: Option<i32>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
struct CreateSubscriptionRequest {
    mac_address: String,
    duration_days: i32,
    account_name: String,
    phone: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
struct ExtendSubscriptionRequest {
    duration_days: i32,
}

// Application state
struct AppState {
    accounts: Mutex<std::collections::HashMap<String, AccountInfo>>,
    client: Client,
}

#[tauri::command]
fn get_mac_address() -> Result<String, String> {
    // Get MAC address using uuid crate
    let mac = uuid::Uuid::new_v4().to_string(); // Placeholder - will be replaced with actual MAC
    
    // Try to get actual MAC address
    #[cfg(target_os = "linux")]
    {
        if let Ok(output) = std::process::Command::new("cat")
            .arg("/sys/class/net/eth0/address")
            .output()
        {
            if output.status.success() {
                return Ok(String::from_utf8_lossy(&output.stdout).trim().to_uppercase());
            }
        }
        
        // Try other interfaces
        for iface in ["wlan0", "enp0s3", "eno1", "eth0"] {
            let path = format!("/sys/class/net/{}/address", iface);
            if let Ok(content) = std::fs::read_to_string(&path) {
                let mac = content.trim().to_uppercase();
                if !mac.is_empty() && mac != "00:00:00:00:00:00" {
                    return Ok(mac);
                }
            }
        }
    }
    
    #[cfg(target_os = "windows")]
    {
        if let Ok(output) = std::process::Command::new("wmic")
            .args(&["nic", "where", "PhysicalAdapter=true", "get", "MACAddress"])
            .output()
        {
            if output.status.success() {
                let stdout = String::from_utf8_lossy(&output.stdout);
                for line in stdout.lines() {
                    let trimmed = line.trim();
                    if !trimmed.is_empty() && !trimmed.starts_with("MacAddress") {
                        return Ok(trimmed.replace("-", ":").to_uppercase());
                    }
                }
            }
        }
    }
    
    #[cfg(target_os = "macos")]
    {
        if let Ok(output) = std::process::Command::new("networksetup")
            .args(&["-listallhardwareports"])
            .output()
        {
            if output.status.success() {
                let stdout = String::from_utf8_lossy(&output.stdout);
                for line in stdout.lines() {
                    if line.contains("Ethernet Address:") {
                        let mac = line.split(":").nth(1).unwrap_or("").trim().to_uppercase();
                        if !mac.is_empty() {
                            return Ok(mac);
                        }
                    }
                }
            }
        }
    }
    
    // Fallback: generate a unique ID based on machine
    Ok(format!("{}-{}", 
        std::env::var("COMPUTERNAME").unwrap_or_else(|_| "UNKNOWN".to_string()),
        mac.split('-').next().unwrap_or("000000").to_uppercase()))
}

#[tauri::command]
async fn check_subscription(
    mac_address: String,
    state: tauri::State<'_, AppState>,
) -> Result<SubscriptionResponse, String> {
    let url = format!("{}/subscription/{}/verify", API_BASE_URL, mac_address);
    
    match state.client.get(&url).send().await {
        Ok(response) => {
            if response.status().is_success() {
                match response.json::<SubscriptionResponse>().await {
                    Ok(data) => {
                        // If valid, also get full subscription details
                        if data.is_valid {
                            let details_url = format!("{}/subscription/{}", API_BASE_URL, mac_address);
                            if let Ok(details_resp) = state.client.get(&details_url).send().await {
                                if details_resp.status().is_success() {
                                    if let Ok(details) = details_resp.json::<serde_json::Value>().await {
                                        if let Some(sub) = details.get("subscription") {
                                            return Ok(SubscriptionResponse {
                                                is_valid: true,
                                                message: data.message,
                                                start_date: sub.get("start_date").and_then(|v| v.as_str()).map(String::from),
                                                end_date: sub.get("end_date").and_then(|v| v.as_str()).map(String::from),
                                                days_remaining: data.days_remaining,
                                            });
                                        }
                                    }
                                }
                            }
                        }
                        Ok(data)
                    }
                    Err(e) => Err(format!("Failed to parse response: {}", e)),
                }
            } else {
                Err(format!("API error: {}", response.status()))
            }
        }
        Err(e) => Err(format!("Connection error: {}", e)),
    }
}

#[tauri::command]
async fn create_subscription(
    mac_address: String,
    duration_days: i32,
    account_name: String,
    phone: String,
    state: tauri::State<'_, AppState>,
) -> Result<SubscriptionResponse, String> {
    let url = format!("{}/subscription", API_BASE_URL);
    
    let request_body = CreateSubscriptionRequest {
        mac_address: mac_address.clone(),
        duration_days,
        account_name: account_name.clone(),
        phone: phone.clone(),
    };
    
    match state.client.post(&url).json(&request_body).send().await {
        Ok(response) => {
            if response.status().is_success() || response.status() == 201 {
                // Save account info
                {
                    let mut accounts = state.accounts.lock().unwrap();
                    accounts.insert(mac_address, AccountInfo {
                        account_name,
                        phone,
                    });
                }
                
                // Get subscription details
                check_subscription(mac_address, state).await
            } else {
                let error_text = response.text().await.unwrap_or_else(|_| "Unknown error".to_string());
                Err(format!("API error: {}", error_text))
            }
        }
        Err(e) => Err(format!("Connection error: {}", e)),
    }
}

#[tauri::command]
async fn extend_subscription(
    mac_address: String,
    duration_days: i32,
    state: tauri::State<'_, AppState>,
) -> Result<SubscriptionResponse, String> {
    let url = format!("{}/subscription/{}", API_BASE_URL, mac_address);
    
    let request_body = ExtendSubscriptionRequest { duration_days };
    
    match state.client.put(&url).json(&request_body).send().await {
        Ok(response) => {
            if response.status().is_success() {
                check_subscription(mac_address, state).await
            } else {
                let error_text = response.text().await.unwrap_or_else(|_| "Unknown error".to_string());
                Err(format!("API error: {}", error_text))
            }
        }
        Err(e) => Err(format!("Connection error: {}", e)),
    }
}

#[tauri::command]
fn get_account_info(
    mac_address: String,
    state: tauri::State<'_, AppState>,
) -> Option<AccountInfo> {
    let accounts = state.accounts.lock().unwrap();
    accounts.get(&mac_address).cloned()
}

fn main() {
    tauri::Builder::default()
        .manage(AppState {
            accounts: Mutex::new(std::collections::HashMap::new()),
            client: Client::new(),
        })
        .invoke_handler(tauri::generate_handler![
            get_mac_address,
            check_subscription,
            create_subscription,
            extend_subscription,
            get_account_info
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
