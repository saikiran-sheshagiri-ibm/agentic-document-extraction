// Cosmos DB module

param location string
param baseName string
param environment string
param tags object

var accountName = '${baseName}-cosmos-${environment}'
var databaseName = 'fsi-documents'

resource cosmosAccount 'Microsoft.DocumentDB/databaseAccounts@2023-04-15' = {
  name: accountName
  location: location
  tags: tags
  kind: 'GlobalDocumentDB'
  properties: {
    databaseAccountOfferType: 'Standard'
    consistencyPolicy: {
      defaultConsistencyLevel: 'Session'
    }
    locations: [
      {
        locationName: location
        failoverPriority: 0
      }
    ]
    enableAutomaticFailover: false
    enableMultipleWriteLocations: false
  }
}

resource database 'Microsoft.DocumentDB/databaseAccounts/sqlDatabases@2023-04-15' = {
  parent: cosmosAccount
  name: databaseName
  properties: {
    resource: {
      id: databaseName
    }
    options: {
      throughput: 400
    }
  }
}

// Containers
var containers = [
  { name: 'documents', partitionKey: '/tenantId' }
  { name: 'extraction_results', partitionKey: '/tenantId' }
  { name: 'tenants', partitionKey: '/id' }
  { name: 'audit_logs', partitionKey: '/tenantId' }
]

resource cosmosContainers 'Microsoft.DocumentDB/databaseAccounts/sqlDatabases/containers@2023-04-15' = [for container in containers: {
  parent: database
  name: container.name
  properties: {
    resource: {
      id: container.name
      partitionKey: {
        paths: [
          container.partitionKey
        ]
        kind: 'Hash'
      }
    }
    options: {}
  }
}]

output endpoint string = cosmosAccount.properties.documentEndpoint
output accountName string = cosmosAccount.name
