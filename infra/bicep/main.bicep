// Main Bicep template for FSI Document Extraction Platform

@description('Environment name')
@allowed(['dev', 'staging', 'prod'])
param environment string = 'dev'

@description('Azure region for resources')
param location string = resourceGroup().location

@description('Base name for resources')
param baseName string = 'fsi-docextract'

@description('Tags for all resources')
param tags object = {
  Environment: environment
  Application: 'FSI Document Extraction'
  ManagedBy: 'Bicep'
}

// Cosmos DB
module cosmosDb 'modules/cosmos.bicep' = {
  name: 'cosmosDb'
  params: {
    location: location
    baseName: baseName
    environment: environment
    tags: tags
  }
}

// Storage Account
module storage 'modules/storage.bicep' = {
  name: 'storage'
  params: {
    location: location
    baseName: baseName
    environment: environment
    tags: tags
  }
}

// Document Intelligence
module documentIntelligence 'modules/document-intelligence.bicep' = {
  name: 'documentIntelligence'
  params: {
    location: location
    baseName: baseName
    environment: environment
    tags: tags
  }
}

// Azure OpenAI
module openai 'modules/openai.bicep' = {
  name: 'openai'
  params: {
    location: location
    baseName: baseName
    environment: environment
    tags: tags
  }
}

// Container Apps
module containerApps 'modules/container-apps.bicep' = {
  name: 'containerApps'
  params: {
    location: location
    baseName: baseName
    environment: environment
    tags: tags
    cosmosEndpoint: cosmosDb.outputs.endpoint
    storageAccountName: storage.outputs.accountName
    documentIntelligenceEndpoint: documentIntelligence.outputs.endpoint
    openaiEndpoint: openai.outputs.endpoint
  }
}

// Monitoring
module monitoring 'modules/monitoring.bicep' = {
  name: 'monitoring'
  params: {
    location: location
    baseName: baseName
    environment: environment
    tags: tags
  }
}

// Outputs
output cosmosEndpoint string = cosmosDb.outputs.endpoint
output storageAccountName string = storage.outputs.accountName
output documentIntelligenceEndpoint string = documentIntelligence.outputs.endpoint
output openaiEndpoint string = openai.outputs.endpoint
output appInsightsConnectionString string = monitoring.outputs.connectionString
